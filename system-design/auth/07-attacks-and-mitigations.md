# OAuth attacks and mitigations: what goes wrong and the one-line fix for each

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Grant types](./05-grant-types.md), [OpenID Connect, SSO and SAML](./06-openid-connect-and-sso.md), [Sessions, cookies and CSRF](./01-sessions-cookies-and-csrf.md)

*Question this note answers: how do real OAuth deployments get broken, which parameter or rule stops each attack, and where should a browser app keep its tokens?*

## Why it matters to me

OAuth's parameters (`state`, `nonce`, PKCE, `iss`, `resource`, exact redirect matching) only make sense as answers to attacks. If I can name the attack, I can say why a parameter exists, and I can review a client's integration instead of copying a tutorial. The MCP OAuth breakages in [MCP OAuth across clients](../../ai-engineering/safety/mcp-oauth-across-clients.md) are this note in practice.

## 1. The attack table

Grouped by where the attack lands. Section numbers are from RFC 9700, the OAuth 2.0 Security Best Current Practice (January 2025).

**On the redirect (front channel)**

| Attack | What happens | Mitigation |
| --- | --- | --- |
| **Redirect URI manipulation** (4.1) | The AS accepts a loosely matched `redirect_uri` (prefix or wildcard), so the code goes to `https://app.example.com.evil.net/` or an attacker page on the same domain | AS: **exact string match** of pre-registered URIs (only the port may vary on loopback) |
| **Open redirector** (4.11) | A page on the client or AS forwards the browser to any URL in a parameter, and the code or token rides along | Never build pages that redirect to arbitrary URLs |
| **CSRF on the callback** (4.7) | The attacker makes your browser hit your callback with **their** code, so you end up linked to the attacker's account (and upload your files into it) | `state` bound to the user's session, or PKCE, or OIDC `nonce` |
| **Code injection** (4.5) | An attacker who stole a code plays it into their own session at the real client | **PKCE**: the code is useless without the verifier from the original session |
| **PKCE downgrade** (4.8) | The attacker strips `code_challenge` from the request so no verifier is needed later | AS rejects a `code_verifier` when no challenge was sent, and requires PKCE |
| **Mix-up** (4.4) | A client that talks to several AS is tricked into sending a code from honest AS-A to attacker AS-B | Check the `iss` parameter on the response (RFC 9207), or use a distinct redirect URI per AS |
| **Leakage via `Referer` and history** (4.2, 4.3) | Codes or tokens in URLs end up in logs, history and the `Referer` header of the next page | Code flow only (no tokens in URLs), single-use short-lived codes, `Referrer-Policy: no-referrer` on the callback |
| **Clickjacking** (4.16) | The consent page is framed invisibly and the user is tricked into clicking Approve | AS sends `Content-Security-Policy: frame-ancestors` (or `X-Frame-Options`) |
| **307 redirect** (4.12) | The AS redirects a POST that carried the user's password with HTTP 307, so the browser re-sends the password to the client | Use 303 after a credential POST |

**On tokens**

| Attack | What happens | Mitigation |
| --- | --- | --- |
| **Stolen access token replay** (4.10) | A bearer token leaks (logs, a compromised API, XSS) and is used elsewhere | Short lifetimes; **audience restriction** so it works at one API only; **sender-constrained** tokens (DPoP, mTLS) so it's useless without the client's key |
| **Counterfeit or compromised resource server** (4.9) | The client sends its token to a fake or breached API, which replays it at the real one | Audience-restricted tokens (`resource` parameter); sender-constraining |
| **Refresh token theft** (4.14) | A long-lived refresh token is stolen from a public client | Rotation with reuse detection, or sender-constraining. MUST for public clients |
| **Access token injection** (4.6) | An app logs users in with an access token that was issued to a different client | Use OIDC ID tokens for login and check their `aud` ([note 6](./06-openid-connect-and-sso.md)) |
| **JWT algorithm tricks** | `alg: none`, or RS256 switched to HS256 | Algorithm allow-list in the validator ([note 3](./03-jwts-and-token-validation.md)) |
| **Missing `aud`/`exp` checks** | An API accepts tokens for other services or expired tokens | The validation checklist in [note 3](./03-jwts-and-token-validation.md) |

**On people and clients**

| Attack | What happens | Mitigation |
| --- | --- | --- |
| **Consent phishing** (illicit consent grant) | A malicious app with a trustworthy name asks for broad scopes; the user approves, and the attacker reads mail with no password stolen and MFA intact | Admin consent policies, verified publishers, scope review, alerts on new grants |
| **Device-code phishing** | The attacker starts a device flow and sends the victim the user code ([note 5](./05-grant-types.md#4-device-authorisation-grant-rfc-8628)) | Clear consent text, short code lifetime, disable the device grant where nobody needs it |
| **Client impersonating the user** (4.15) | With client credentials, a client picks a `client_id` that an API mistakes for a user's `sub` | APIs must not confuse a client's `sub` with a user's |
| **SSRF through metadata URLs** | The AS fetches a URL the caller chose (a client metadata document, a `jwks_uri`) and hits internal addresses | Fetch with SSRF controls ([SSRF and the confused deputy](../../ai-engineering/safety/ssrf-and-confused-deputy.md)) |

The consent-phishing and device-code rows come from general knowledge and RFC 8628's security section, not RFC 9700.

## 2. Sender-constrained tokens: DPoP and mTLS

A bearer token works for anyone who has it. A **sender-constrained** token also needs a private key that never leaves the client.

**DPoP** (Demonstrating Proof of Possession, RFC 9449, September 2023):

1. The client makes a key pair.
2. With every token request and every API call it sends a `DPoP` header: a small JWT with `typ: dpop+jwt`, its public key (`jwk`) in the header, and claims `jti` (unique), `htm` (HTTP method), `htu` (URL), `iat`, plus `ath` (hash of the access token) on API calls.
3. The AS binds the access token to that key: claim `cnf: {"jkt": "<thumbprint of the public key>"}`, and `token_type: DPoP`.
4. The API receives `Authorization: DPoP <token>` and a fresh proof, checks the proof's signature against the key in `cnf`, the method and URL, and that `jti` hasn't been seen.

A thief with the token but not the key can't make a valid proof. **mTLS** (RFC 8705) does the same with the client's TLS certificate, which suits server-to-server; DPoP suits browsers and mobile apps, where client certificates are painful. MCP lists a DPoP profile as an experimental authorisation extension.

## 3. Where should a browser app keep tokens?

From the IETF draft *OAuth 2.0 for Browser-Based Apps* (draft 26, now in the RFC Editor queue as a Best Current Practice), most secure first:

| Pattern | How | Exposure to XSS |
| --- | --- | --- |
| **Backend for frontend (BFF)** | A server-side component is the confidential OAuth client, keeps all tokens, gives the browser only an `HttpOnly`, `Secure`, `SameSite=Strict`, `__Host-` session cookie, and proxies API calls adding the token | Attacker script can make calls while the page is open, but can't steal tokens. **Strongly recommended for business and sensitive apps** |
| **Token-mediating backend** | The backend runs the flow and keeps the refresh token, but hands the access token to the browser | The access token can be stolen |
| **Browser-only client** | The SPA runs code + PKCE as a public client and holds every token itself | Everything can be stolen |

Whatever the pattern, `localStorage` is readable by any script on the origin, so a single XSS bug exposes every token stored there.

## Worked example: a security review of one integration

A client's SPA connects to their CRM's API. What I found, and what I'd change:

| Finding | Risk | Fix |
| --- | --- | --- |
| AS allows redirect URIs matching `https://*.client.com/*` | Any subdomain or page can receive codes | Register exact URIs |
| SPA uses the implicit flow and stores the token in `localStorage` | Token leaks through history and any XSS | BFF with code + PKCE; tokens never in the browser |
| API checks signature and `exp` but not `aud` | A token for the marketing API works at the CRM | Check `aud`; request tokens with `resource` |
| Refresh tokens live 90 days, no rotation | One theft gives 90 days of access | Rotation with reuse detection; idle timeout |
| Any employee can consent to any third-party app | Consent phishing | Admin consent for new apps; alert on high-risk scopes |

**Interview line:** "Each OAuth parameter answers an attack: exact redirect matching stops code theft by redirect, `state` or PKCE stops CSRF, PKCE stops code injection, `iss` stops mix-up, `resource` and `aud` stop token replay across APIs, and DPoP or mTLS make a stolen token useless. For browser apps I keep tokens in a backend-for-frontend so the browser only has an HttpOnly cookie."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does exact redirect matching stop? | Codes going to attacker-controlled URLs |
| `state` vs PKCE? | Both stop CSRF on the callback; PKCE also stops code injection and doesn't rely on the client checking `state` |
| What is a mix-up attack? | A client sends a code from one AS to another, attacker-run AS. Fix: check `iss` |
| What is PKCE downgrade? | Stripping the challenge so no verifier is needed. Fix: AS rejects a verifier when no challenge was sent |
| Bearer vs DPoP token? | DPoP needs a fresh signed proof from the client's key on every call |
| Where should an SPA keep tokens? | Not in the browser: a backend-for-frontend holds them, the browser holds an HttpOnly cookie |
| What is consent phishing? | A malicious app gets broad scopes by user approval; no password is stolen |
| Why `Referrer-Policy` on the callback? | So the code in the URL isn't sent to the next site the page links to |

## Sources

- [RFC 9700, OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html), IETF, January 2025 (BCP 240): sections 2 and 4.1 to 4.17.
- [RFC 9207, Authorization Server Issuer Identification](https://www.rfc-editor.org/rfc/rfc9207), IETF.
- [RFC 9449, DPoP](https://www.rfc-editor.org/rfc/rfc9449.html), IETF, September 2023: proof JWT, `cnf.jkt`, the `DPoP` scheme.
- [RFC 8705, Mutual-TLS](https://www.rfc-editor.org/rfc/rfc8705), IETF.
- [OAuth 2.0 for Browser-Based Apps, draft 26](https://datatracker.ietf.org/doc/draft-ietf-oauth-browser-based-apps/), IETF OAuth WG, December 2025, in the RFC Editor queue: the three patterns and the BFF cookie rules.
- [RFC 8628 section 5](https://www.rfc-editor.org/rfc/rfc8628.html), IETF: device flow phishing.
- [MCP authorization extensions](https://github.com/modelcontextprotocol/ext-auth): DPoP profile (experimental).
- Added by me: the grouping, the review example.

---

**Next: [OAuth in system design and AI systems](./08-oauth-in-system-design-and-ai.md)**

[Up one level](./README.md) · [System design](../README.md)
