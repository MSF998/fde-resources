# OAuth: the problem it solves, the four roles and the tokens

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Sessions, cookies and CSRF](./01-sessions-cookies-and-csrf.md), [Hashes, signatures and TLS](./02-hashes-signatures-and-tls.md), [JWTs and token validation](./03-jwts-and-token-validation.md)

*Question this note answers: what is OAuth for, who are the parties, what does each token do, and what changed between OAuth 2.0 and OAuth 2.1?*

## Why it matters to me

On a client site, "connect our agent to ServiceNow, Jira and Google Drive for each employee" is an OAuth problem. So is "let the agent call our internal APIs as itself". MCP's authorisation spec, AgentCore Identity and the MCP Python SDK 2.4 OAuth client all assume these words. This note is the vocabulary; [note 5](./05-grant-types.md) is the flows.

## 1. The problem: delegated, limited access

OAuth is a **delegation** framework. A user lets an application act on their data at another service **without giving the application their password**, and with limits:

| What the app gets | Instead of |
| --- | --- |
| A **token** | The user's password |
| Only some permissions (**scopes**) | Everything the user can do |
| For a limited time (**expiry**) | Until the password changes |
| For one API (**audience**) | Every service that password opens |
| That the user (or an admin) can **revoke** alone | Changing the password and breaking every other app |

OAuth is about **authorisation**, not login. It says "this client may read tickets for user 8812", not "the person at the keyboard is user 8812". Login on top of OAuth is OpenID Connect ([note 6](./06-openid-connect-and-sso.md)).

## 2. The four roles

| Role | Who | ITSM example |
| --- | --- | --- |
| **Resource owner** | The person (or organisation) who owns the data and consents | An Accenture service-desk agent |
| **Client** | The application that wants access | My ticket-summary agent |
| **Authorisation server (AS)** | Signs the user in, asks for consent, issues tokens | The company's Entra ID or Okta, or ServiceNow's own OAuth server |
| **Resource server (RS)** | The API that holds the data and accepts tokens | The ServiceNow Table API |

The AS and RS can be one product (ServiceNow is both) or separate (Okta issues, your API checks). Keeping them separate is the scalable design: one AS, many APIs.

## 3. Client types

| Type | Can it keep a secret? | Examples | Must prove itself with |
| --- | --- | --- | --- |
| **Confidential** | Yes, it runs on a server you control | A web app backend, a backend-for-frontend, a batch job | A client secret, or better a private key (`private_key_jwt`) or mTLS |
| **Public** | No, the code is on the user's device | A single-page app in the browser, a mobile app, a CLI, a desktop app | Nothing; PKCE protects its flow instead |

OAuth 2.1 names three **client profiles**: web applications (confidential), browser-based applications and native applications (both usually public). A secret shipped inside a mobile app or JavaScript bundle is not a secret: anyone can extract it.

## 4. Endpoints and channels

| Endpoint | Where | Called how |
| --- | --- | --- |
| **Authorisation endpoint** (`/authorize`) | AS | The **browser** is sent there; the user logs in and consents |
| **Redirection endpoint** (`redirect_uri`, the callback) | Client | The AS sends the browser back here with a code |
| **Token endpoint** (`/token`) | AS | The **client** calls it directly, server to server, to swap a code or refresh token for tokens |
| Optional: introspection, revocation, JWKS, device authorisation, metadata (`/.well-known/oauth-authorization-server`, RFC 8414) | AS | Directly |

**Front channel** means through the browser, by redirects: visible in history, logs and `Referer` headers, and open to tampering. **Back channel** means a direct HTTPS call between servers. The core OAuth rule: only short-lived, single-use, useless-alone things (the authorisation code) travel the front channel; tokens travel the back channel.

## 5. The tokens

| Token | Who holds it | Sent to | Lifetime | Job |
| --- | --- | --- | --- | --- |
| **Authorisation code** | Client, briefly | Token endpoint, once | Seconds to minutes; OAuth 2.1 recommends at most 10 minutes. Single use | Proof that the user consented, swapped for tokens |
| **Access token** | Client | Resource server, in `Authorization: Bearer ...` | Minutes to an hour | Calls the API |
| **Refresh token** | Client | **Only** the token endpoint | Hours to months | Gets new access tokens without asking the user again |
| **ID token** (OIDC only) | Client | **Nobody**: the client reads it | Minutes | Tells the client who logged in ([note 6](./06-openid-connect-and-sso.md)) |

The access token's format is up to the AS: a JWT ([note 3](./03-jwts-and-token-validation.md)) or an opaque string. To the client it is always opaque: the client should not parse it, only send it.

Access tokens are sent in the `Authorization` header, never in a URL query string, which ends up in logs and browser history.

## 6. Scopes, audience and consent

- **Scope:** a named permission the client asks for, such as `tickets:read` or Google's `https://www.googleapis.com/auth/drive.readonly`. The user sees them on the consent screen. The AS may grant fewer than asked, and the token response says which were granted.
- **Audience / resource:** which API the token is for. **Resource indicators** (RFC 8707) let the client say `resource=https://tickets.example.com`, and the AS writes that into `aud`. Without it, one token can work at every API that trusts the AS.
- **Consent:** the user's approval of client plus scopes. Enterprises often replace user consent with **admin consent**: an admin approves an app for everyone, so employees aren't asked.

**Least privilege:** ask for the smallest scopes, for one audience, for a short time. Ask for more only when needed (**incremental** or **step-up** authorisation; MCP servers do this with a `403 insufficient_scope` challenge).

## 7. OAuth 2.0 vs OAuth 2.1

OAuth 2.0 is RFC 6749 plus bearer token usage, RFC 6750 (2012). OAuth 2.1 is an IETF draft (draft 18, 11 December 2026, still not an RFC) that replaces both and folds in a decade of security advice, mostly from the Security BCP (RFC 9700, January 2025).

| Change in 2.1 | Why |
| --- | --- |
| **PKCE required** for the authorisation code grant | Stops stolen or injected codes ([note 5](./05-grant-types.md)) |
| **Implicit grant removed** (tokens straight in the redirect URL) | Tokens leaked through history and `Referer` |
| **Resource owner password grant removed** (client collects the password) | Defeats the point of OAuth |
| **Redirect URIs must match exactly** (except the port on loopback) | Codes sent to attacker URLs through loose matching |
| **No bearer tokens in query strings** | Logs and history |
| **Refresh tokens for public clients** must be sender-constrained or rotated (RFC 9700) | Stolen refresh tokens |

If someone says "we implement OAuth 2.1", in practice they mean "OAuth 2.0 configured per RFC 9700". MCP's spec builds on OAuth 2.1.

## Worked example: who's who when my agent reads ServiceNow

The agent (client, confidential, running on AWS) needs to read incidents assigned to the logged-in engineer.

1. The engineer clicks "Connect ServiceNow". The browser goes to ServiceNow's `/oauth_auth.do` (authorisation endpoint, front channel) with `client_id=ticket-agent`, `scope=useraccount`, `redirect_uri=https://agent.example.com/callback`, PKCE challenge, `state`.
2. The engineer logs in (via company SSO) and approves. The browser returns to `/callback?code=...&state=...`.
3. The agent's backend POSTs the code, PKCE verifier and its own client credentials to `/oauth_token.do` (token endpoint, back channel) and receives an access token (30 minutes) and a refresh token.
4. Every call to `/api/now/table/incident` carries `Authorization: Bearer <access token>`. ServiceNow (resource server) applies the engineer's own ACLs: the agent sees exactly what the engineer may see, no more.
5. When the access token expires, the agent uses the refresh token at `/oauth_token.do`. When the engineer leaves the company, IT disables the account and the refresh token stops working.

The endpoint paths are ServiceNow's documented ones; scope names vary by instance setup, so check the client's configuration.

**Interview line:** "OAuth lets a client act for a user with a token instead of a password. The user authenticates at the authorisation server, the client gets a short-lived access token scoped to one API plus a refresh token, and the resource server checks the token on every call. Codes go through the browser; tokens never do."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Is OAuth for login? | No, for delegated authorisation. Login is OpenID Connect on top |
| Name the four roles | Resource owner, client, authorisation server, resource server |
| Confidential vs public client? | Confidential can keep a secret (server). Public can't (browser, mobile, CLI) |
| Front vs back channel? | Front: via browser redirects. Back: direct server-to-server HTTPS |
| Why does the code go through the browser but not the token? | The code is single-use, short-lived and useless without the client's PKCE verifier or secret |
| Access vs refresh token? | Access: short, sent to APIs. Refresh: long, sent only to the AS |
| What does the `resource` parameter do? | Names the API, so the token's `aud` is limited to it (RFC 8707) |
| What did OAuth 2.1 remove? | Implicit and password grants, loose redirect matching, tokens in query strings |

## Sources

- [RFC 6749, The OAuth 2.0 Authorization Framework](https://www.rfc-editor.org/rfc/rfc6749), IETF, 2012: roles, client types, endpoints, the photo-printing motivation in section 1.
- [RFC 6750, Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750), IETF.
- [The OAuth 2.1 Authorization Framework, draft 18](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/), IETF OAuth WG, 11 December 2026: client profiles, exact redirect matching, 10-minute code lifetime, PKCE required.
- [RFC 9700, OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html), IETF, January 2025.
- [RFC 8707, Resource Indicators](https://www.rfc-editor.org/rfc/rfc8707.html) and [RFC 8414, Authorization Server Metadata](https://www.rfc-editor.org/rfc/rfc8414), IETF.
- Added by me: the ServiceNow walk-through. Not checked against a source in this note: ServiceNow's endpoint paths and token lifetimes. Confirm in the instance's OAuth settings before quoting them.

---

**Next: [Grant types](./05-grant-types.md)**

[Up one level](./README.md) · [System design](../README.md)
