# OpenID Connect, SSO and SAML: putting login on top of OAuth

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Grant types](./05-grant-types.md), [JWTs and token validation](./03-jwts-and-token-validation.md)

*Question this note answers: why isn't an OAuth access token proof of who logged in, what does OpenID Connect add, and how do enterprise single sign-on, SAML and user provisioning fit?*

## Why it matters to me

Every enterprise I deploy into already has an identity provider (Entra ID, Okta, Ping, Google Workspace), and the first integration question is "how do users sign in to the thing you're building?". The answer is almost always "OIDC against the client's IdP", sometimes "SAML because that's what their IdP team supports". Knowing the difference between an ID token and an access token prevents a classic security bug.

## 1. Why OAuth alone is not login

An access token says "the bearer may call this API". It does not say "the person at your app is user 8812", because:

- the client is not its audience: the token is for the API, and the client isn't supposed to read it;
- it may not identify the user at all, or say when or how they authenticated;
- **token substitution:** if your app logs people in by "whoever this access token belongs to", an attacker who got a token issued to **their own** malicious app (for the same user) can hand it to yours and log in as that user.

Login needs a token **addressed to the client**, saying **who** authenticated, **when**, and tied to **this** login attempt. That is the ID token.

## 2. What OpenID Connect adds

OpenID Connect (OIDC, OpenID Foundation, Core 1.0) is OAuth 2.0 plus:

| Addition | What it is |
| --- | --- |
| The `openid` scope | Turns an OAuth request into an OIDC one. "OpenID Connect requests MUST contain the openid scope value" |
| **ID token** | A signed JWT about the authentication, returned from the token endpoint next to the access token |
| `nonce` | A random value the client sends in the authorisation request; the AS copies it into the ID token, tying the token to this login |
| **UserInfo endpoint** | An API (called with the access token) that returns profile claims |
| Standard scopes | `profile`, `email`, `address`, `phone`: bundles of user claims |
| **Discovery** | `/.well-known/openid-configuration` lists the issuer, endpoints, `jwks_uri` and supported features |
| Roles renamed | The AS is the **OpenID Provider** (OP); the client is the **Relying Party** (RP) |

ID token claims: required `iss`, `sub`, `aud` (the client's own `client_id`), `exp`, `iat`; often `nonce`, `auth_time` (when the user actually logged in), `acr` and `amr` (how strongly: password, MFA), `azp`.

**Client-side validation** (OIDC Core 3.1.3.7, abbreviated): verify the signature with the OP's keys; `iss` equals the expected issuer; `aud` contains **your** `client_id`; `exp` in the future; `nonce` equals the one you sent. Then the user is `iss` + `sub` together: `sub` is only unique within one issuer, so never key accounts on `sub` alone, and never on `email` (users change it, and some IdPs let users set it unverified).

## 3. ID token vs access token

| | ID token | Access token |
| --- | --- | --- |
| Defined by | OpenID Connect | OAuth |
| Audience | The client | The API (resource server) |
| Format | Always a JWT | JWT or opaque |
| The client should | Validate and read it, then create its own session | Not parse it; just send it |
| Send it to an API? | **Never** | Yes, that's its job |
| Answers | Who logged in, when, how | What may be accessed |

## 4. Single sign-on and the enterprise IdP

**Single sign-on (SSO):** the user signs in once at the company **identity provider (IdP)** and then opens many apps without signing in again. Each app (a relying party or **service provider, SP**) trusts the IdP and keeps its own session, usually a cookie ([note 1](./01-sessions-cookies-and-csrf.md)).

```mermaid
flowchart LR
    U[Employee's browser] -->|1 open app| A[Ticket app, OIDC client]
    A -->|2 redirect: authorize, scope openid| IDP[Company IdP: Entra ID or Okta]
    IDP -->|3 already signed in today, no prompt| IDP
    IDP -->|4 code| A
    A -->|5 token request: ID token, access token| IDP
    A -->|6 own session cookie| U
```

| | OIDC | SAML 2.0 |
| --- | --- | --- |
| Year, body | 2014, OpenID Foundation | 2005, OASIS |
| Token | JSON ID token (JWT) | XML **assertion**, signed with XML Signature |
| Transport | Redirects plus a back-channel token call | Browser POSTs the assertion to the app (front channel) |
| Also does API authorisation? | Yes, it is OAuth underneath | No, login only |
| Mobile and SPA | Natural | Awkward |
| Where you meet it | New apps, consumer login, cloud consoles | Older enterprise apps, many corporate IdP teams |

Rule of thumb: build OIDC; support SAML when the client's IdP team insists.

**Provisioning** is separate from login. SSO lets a user in; **SCIM** (System for Cross-domain Identity Management, RFC 7643 and 7644) lets the IdP create, update and deactivate users and groups in your app, so leavers lose access the day HR offboards them. Enterprise buyers often ask for both. **Just-in-time provisioning** (create the account at first login) is the lighter alternative, but it can't deactivate anyone.

**Logout** is the hard part of SSO: each app has its own session. OIDC has RP-initiated logout (the app sends the user to the IdP to sign out) and back-channel logout (the IdP calls each app's logout endpoint). Short app sessions are the practical backstop.

## 5. Mapping identity to permissions

The ID token tells you **who**. Your app still decides **what**:

- **RBAC** (role-based access control): users get roles (from IdP **group** claims or your own table), roles get permissions.
- **ABAC** (attribute-based): rules over attributes, such as "may close tickets in their own assignment group".
- Keep the mapping in your app or a policy engine; don't trust a `role` claim from an IdP you don't control unless the integration agreed on it.

## Worked example: decoding an ID token

The ticket app sent `nonce=n-0S6_WzA2Mj` in the authorisation request. The ID token's payload:

```json
{"iss": "https://login.example-idp.com/tenant-42/v2.0", "sub": "AAAAAAAAAAAAAAAAAAAAAIkzqFVrSaSaFHy782bbtaQ",
 "aud": "ticket-ui", "exp": 1797764200, "iat": 1797760600, "auth_time": 1797760590,
 "nonce": "n-0S6_WzA2Mj", "amr": ["pwd", "mfa"], "email": "msf@example.com", "groups": ["it-service-desk"]}
```

The app checks the signature against the IdP's JWKS, `iss` equals the tenant's issuer, `aud` is `ticket-ui`, `exp` is ahead, `nonce` matches. It finds or creates the account keyed on (`iss`, `sub`), maps `it-service-desk` to the role `agent`, starts its own 30-minute session cookie, and discards the ID token. The access token (audience: the ticket API) goes to a server-side store for API calls.

**Interview line:** "OAuth gives an app access to an API; OpenID Connect tells the app who signed in. The ID token is for the client, validated with issuer, audience, expiry and nonce, and never sent to an API. In an enterprise I integrate with the customer's IdP over OIDC, or SAML if that's their standard, and use SCIM so deprovisioning is immediate."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What makes a request OIDC? | The `openid` scope |
| ID token audience? | The client's own `client_id` |
| What is `nonce` for? | Binds the ID token to this login attempt, stopping replay of an old ID token |
| Which claims identify a user? | `iss` plus `sub` together. Not `email` |
| Can I send the ID token to my API? | No. Send the access token |
| OIDC vs SAML? | OIDC: JSON, OAuth-based, good for SPAs and mobile. SAML: XML assertions, login only, common in older enterprise apps |
| SSO vs SCIM? | SSO signs users in. SCIM creates and removes their accounts |
| What is token substitution? | Logging in with an access token that was issued to a different client |

## Sources

- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html), OpenID Foundation: the `openid` scope, ID token claims, validation steps, flows, UserInfo, standard scopes.
- [OpenID Connect Discovery 1.0](https://openid.net/specs/openid-connect-discovery-1_0.html), OpenID Foundation.
- [RFC 7644, SCIM Protocol](https://www.rfc-editor.org/rfc/rfc7644), IETF.
- [RFC 9700 section 4.6](https://www.rfc-editor.org/rfc/rfc9700.html), IETF: access token injection.
- From general knowledge, not checked in this note: the SAML 2.0 and OIDC dates, and the OIDC logout specs. Confirm before quoting them.
- Added by me: the comparison tables and the decoded token (made-up values).

---

**Next: [Attacks and mitigations](./07-attacks-and-mitigations.md)**

[Up one level](./README.md) · [System design](../README.md)
