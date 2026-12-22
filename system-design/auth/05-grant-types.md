# Grant types: authorisation code with PKCE, client credentials, device flow and refresh tokens

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [OAuth: the problem, roles and tokens](./04-oauth-roles-and-tokens.md), [Hashes, signatures and TLS](./02-hashes-signatures-and-tls.md#2-hashes-one-way-fingerprints)

*Question this note answers: which flow does each kind of client use, what goes over the wire at each step, and why were two of the original flows removed?*

## Why it matters to me

"Which grant would you use for X?" is the most common OAuth interview question, and the answer changes the architecture: a user in a browser, a nightly batch job, a CLI on a server with no browser, and an agent running for hours all need different flows. The MCP Python SDK 2.4 classes map one to one onto this note: `BrowserAuth` and `OAuthApp` run the authorisation code flow, `ClientCredentialsAuth` runs client credentials ([MCP notes](../../ai-engineering/tools-and-mcp/model-context-protocol/notes.md#authorisation)).

## 1. Which grant, at a glance

| Situation | Grant | User present? |
| --- | --- | --- |
| A user signs in through a browser: web app, SPA, mobile, desktop, CLI that can open a browser | **Authorisation code + PKCE** | Yes |
| A service calls an API as **itself** (cron job, backend-to-backend, an agent's own identity) | **Client credentials** | No |
| A device with no browser or keyboard: TV, CLI on a remote server, IoT | **Device authorisation grant** | Yes, on another device |
| An access token expired and the user shouldn't be asked again | **Refresh token** | No |
| A service must call a downstream API **for** the user who called it | **Token exchange** (RFC 8693), [note 8](./08-oauth-in-system-design-and-ai.md) | No (already authorised) |
| ~~Browser app gets tokens straight in the URL~~ | ~~Implicit~~: removed | |
| ~~App collects the user's password~~ | ~~Resource owner password credentials~~: removed | |

## 2. Authorisation code with PKCE

The default for anything with a user. PKCE (RFC 7636, "pixy") lets even a public client run it safely.

```mermaid
sequenceDiagram
    participant U as User's browser
    participant C as Client
    participant AS as Authorisation server
    participant RS as Resource server
    C->>C: make code_verifier, code_challenge = BASE64URL(SHA256(verifier)), state
    C->>U: redirect to /authorize?...&code_challenge=...&state=...
    U->>AS: GET /authorize (user logs in, consents)
    AS->>U: redirect to redirect_uri?code=...&state=...&iss=...
    U->>C: GET /callback?code=...&state=...
    C->>C: check state (and iss)
    C->>AS: POST /token code + code_verifier (+ client auth if confidential)
    AS->>AS: SHA256(verifier) == stored challenge? code unused? redirect_uri matches?
    AS->>C: access_token, refresh_token, expires_in, scope
    C->>RS: GET /api with Authorization: Bearer access_token
```

**Step 1, the authorisation request (front channel):**

```http
GET /authorize?response_type=code
  &client_id=ticket-ui
  &redirect_uri=https%3A%2F%2Fapp.example.com%2Fcallback
  &scope=tickets%3Aread
  &state=xyzABC123
  &code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM
  &code_challenge_method=S256
  &resource=https%3A%2F%2Ftickets.example.com HTTP/1.1
Host: auth.example.com
```

**Step 2, the redirect back:** `https://app.example.com/callback?code=SplxlOBeZQQYbYS6WxSbIA&state=xyzABC123&iss=https%3A%2F%2Fauth.example.com`. The client rejects it unless `state` matches what it stored for this browser and `iss` is the AS it started with.

**Step 3, the token request (back channel):**

```http
POST /token HTTP/1.1
Host: auth.example.com
Content-Type: application/x-www-form-urlencoded
Authorization: Basic dGlja2V0LXVpOnNlY3JldA==        (confidential clients only)

grant_type=authorization_code&code=SplxlOBeZQQYbYS6WxSbIA
&redirect_uri=https%3A%2F%2Fapp.example.com%2Fcallback
&code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk
&resource=https%3A%2F%2Ftickets.example.com
```

```json
{"access_token": "eyJhbGciOiJFUzI1NiIs...", "token_type": "Bearer", "expires_in": 900,
 "refresh_token": "8xLOxBtZp8", "scope": "tickets:read"}
```

**Why PKCE works.** The verifier is 43 to 128 random characters. Only its SHA-256 hash travels in step 1, where an attacker might see it (a malicious app registered for the same custom URL scheme on a phone, a proxy log). The code travels in step 2, where it might also be seen. But redeeming the code in step 3 needs the **verifier**, which never left the client. RFC 7636's own example, checked with Python's `hashlib`: verifier `dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk` gives challenge `E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`.

RFC 9700 rules: public clients MUST use PKCE, confidential clients SHOULD, use `S256` (not `plain`), and the AS must reject a `code_verifier` when the request had no challenge (a **downgrade** attack).

## 3. Client credentials

No user. The client is the resource owner: it gets a token for its **own** permissions.

```http
POST /token HTTP/1.1
Host: auth.example.com
Authorization: Basic bmlnaHRseS1yZXBvcnQ6c2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=reports%3Awrite&resource=https%3A%2F%2Freports.example.com
```

- Only for **confidential** clients. RFC 6749 says the AS should not return a refresh token here: the client can simply ask again.
- The token's `sub` is the client, not a user, so the API must not treat it as one.
- **Client authentication**, weakest to strongest: `client_secret_basic` / `client_secret_post` (a shared secret), `private_key_jwt` (the client signs a short JWT with its private key, RFC 7523), mTLS (RFC 8705). RFC 9700 recommends the asymmetric ones: the AS stores only a public key, so a breach of the AS leaks nothing reusable.
- In cloud workloads, a **workload identity** (an AWS IAM role, a Kubernetes service account token) can stand in for a stored secret. MCP lists workload identity federation as an experimental authorisation extension.

## 4. Device authorisation grant (RFC 8628)

For devices that can show text but not run a browser.

| Step | Who | What |
| --- | --- | --- |
| 1 | Device | `POST /device_authorization client_id=...&scope=...` |
| 2 | AS | Returns `device_code` (secret, for the device), `user_code` (short, for the human, e.g. `WDJB-MJHT`), `verification_uri`, optional `verification_uri_complete` (for a QR code), `expires_in`, `interval` (default 5 seconds) |
| 3 | Device | Shows "Go to example.com/device and enter WDJB-MJHT" |
| 4 | User | Opens that page on their phone, logs in, enters the code, approves |
| 5 | Device | Meanwhile polls `POST /token grant_type=urn:ietf:params:oauth:grant-type:device_code&device_code=...` every `interval` seconds |
| 6 | AS | Answers `authorization_pending` until approved, `slow_down` if polled too fast (the device must add 5 seconds to its interval), `access_denied` or `expired_token`, and finally the tokens |

**Risk: device-code phishing.** An attacker starts the flow on **their** device and sends you the code ("enter this to verify your account"). If you approve, their device gets your tokens. RFC 8628 says the AS should make clear the user is authorising a device and should confirm it is in their possession. User codes need enough entropy plus rate limiting.

## 5. Refresh tokens

```http
POST /token HTTP/1.1
Content-Type: application/x-www-form-urlencoded

grant_type=refresh_token&refresh_token=8xLOxBtZp8&client_id=ticket-ui
```

- The response carries a new access token and, with **rotation**, a **new refresh token**; the old one is now dead.
- **Reuse detection:** if a dead refresh token is ever presented again, either the attacker or the real client is using a stolen copy. The AS can't tell which, so it revokes the whole family and the user signs in again.
- RFC 9700: refresh tokens for **public** clients MUST be sender-constrained (DPoP or mTLS) or rotated.
- A refresh token is bound to the client and the consented scopes; a client may ask for **fewer** scopes on refresh, never more.
- With OpenID Connect providers, ask for refresh tokens with the `offline_access` scope. MCP's spec says clients must not assume one will be issued.

## 6. The two removed grants

| Grant | How it worked | Why it was removed |
| --- | --- | --- |
| **Implicit** (`response_type=token`) | The access token came back **in the redirect URL fragment**, for browser apps before CORS existed | Tokens in URLs leak through history, logs and `Referer`; no way to bind the token to the client. Today a SPA uses code + PKCE |
| **Resource owner password credentials** (`grant_type=password`) | The client collected the user's username and password and sent them to the token endpoint | Exposes the password to the client, can't do MFA or SSO, trains users to type passwords into apps. RFC 9700: MUST NOT be used |

## 7. Extensions you'll hear named

| Name | One line |
| --- | --- |
| **Token exchange** (RFC 8693) | Swap one token for another: narrower audience, or "agent acting for user" with an `act` claim. [Note 8](./08-oauth-in-system-design-and-ai.md) |
| **JWT bearer grant** (RFC 7523) | Present a signed JWT assertion to get an access token; also the basis of `private_key_jwt` |
| **Pushed authorisation requests**, PAR (RFC 9126) | The client POSTs the authorisation parameters to the AS first and puts only a reference in the browser URL, so they can't be read or tampered with in the front channel |
| **CIBA** (OpenID Client-Initiated Backchannel Authentication) | The client asks the AS to ping the user's phone for approval, with no redirect at all. Not covered further here |

## Worked example: picking grants for one product

A support platform has a React web app, a mobile app, a CLI engineers run on bastion hosts, a nightly SLA report job, and an API gateway in front of six services.

| Component | Grant | Notes |
| --- | --- | --- |
| React web app | Code + PKCE, run by a **backend-for-frontend** (a confidential client); the browser gets only a cookie | [Note 7](./07-attacks-and-mitigations.md) explains why |
| Mobile app | Code + PKCE as a **public** client, in the system browser (not an embedded web view), redirect via an app-claimed `https` link | Refresh tokens rotated or DPoP-bound |
| CLI on a bastion (no browser) | Device grant | Short `expires_in` on the code |
| CLI on a laptop | Code + PKCE with a loopback redirect `http://127.0.0.1:<random port>/callback` | Exact match except the port (RFC 8252) |
| Nightly SLA job | Client credentials with `private_key_jwt` | Its own identity, narrow scope `reports:write` |
| Gateway to services | Validates JWTs; services call each other with token exchange or client credentials | [Note 8](./08-oauth-in-system-design-and-ai.md) |

**Interview line:** "If a user is involved and can reach a browser, authorisation code with PKCE, always. If not, client credentials with a private key, not a shared secret. Device grant for input-limited devices. Refresh tokens rotated with reuse detection. I never use implicit or password grants."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does PKCE stop? | A stolen or injected authorisation code being redeemed, because redeeming needs the verifier |
| Why `S256` not `plain`? | `plain` sends the verifier itself in the front channel |
| Does client credentials return a refresh token? | Normally no. The client can just ask again |
| What is `authorization_pending`? | The device grant's "user hasn't approved yet, keep polling" |
| What is refresh token rotation? | Each refresh returns a new refresh token and kills the old one; reuse of an old one revokes the family |
| Why was the implicit grant removed? | Tokens in the redirect URL leak via history, logs and `Referer` |
| Why was the password grant removed? | The client sees the user's password, and MFA and SSO can't work |
| SPA: which grant? | Code + PKCE, ideally through a backend-for-frontend |

## Sources

- [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), IETF: authorisation code, client credentials (section 4.4), refresh tokens (section 6).
- [RFC 7636, PKCE](https://www.rfc-editor.org/rfc/rfc7636), IETF: verifier length, `S256`, the example in appendix B (recomputed with Python).
- [RFC 8628, Device Authorization Grant](https://www.rfc-editor.org/rfc/rfc8628.html), IETF: parameters, polling errors, the 5-second default and increase, phishing and brute-force guidance.
- [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html), IETF, January 2025: PKCE rules, downgrade, refresh token protection, implicit and password grants.
- [RFC 8252, OAuth 2.0 for Native Apps](https://www.rfc-editor.org/rfc/rfc8252), IETF: system browser, loopback redirect, claimed `https` links.
- [RFC 7523](https://www.rfc-editor.org/rfc/rfc7523), [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693.html), [RFC 9126](https://www.rfc-editor.org/rfc/rfc9126), IETF.
- [MCP authorization extensions](https://github.com/modelcontextprotocol/ext-auth): client credentials (stable), workload identity federation (experimental).
- Added by me: the grant picker and the support-platform example.

---

**Next: [OpenID Connect, SSO and SAML](./06-openid-connect-and-sso.md)**

[Up one level](./README.md) · [System design](../README.md)
