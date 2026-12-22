# JWTs and token validation: reading, checking and revoking tokens

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for the OAuth notes that follow.
**Read first:** [Hashes, signatures and TLS](./02-hashes-signatures-and-tls.md)

*Question this note answers: what is inside a JWT, what exactly must an API check before trusting one, and how do you take a token back?*

## Why it matters to me

Most access tokens and every OpenID Connect ID token are JWTs. In the MCP security scan summarised in [state of MCP security](../../ai-engineering/safety/state-of-mcp-security.md), 44.4% of authenticated remote servers skipped the audience check and 36.5% skipped expiry. Those are one-line mistakes in token validation, and "walk me through how your API validates a token" is a standard interview question.

## 1. The three parts

A **JWT** (JSON Web Token, RFC 7519) is `header.payload.signature`, each part base64url-encoded:

```text
eyJhbGciOiJFUzI1NiIsImtpZCI6IjIwMjYtMTIiLCJ0eXAiOiJhdCtqd3QifQ . eyJpc3Mi... . MEUCIQ...
```

| Part | Decoded | Job |
| --- | --- | --- |
| Header | `{"alg":"ES256","kid":"2026-12","typ":"at+jwt"}` | Which algorithm, which key, what kind of token |
| Payload | The **claims** (below) | What the token says |
| Signature | Bytes | Proves the issuer made exactly this header and payload |

Strictly, this is a **JWS** (signed JWT, RFC 7515). A **JWE** is an encrypted JWT, rarely used for access tokens. A signed JWT is readable by anyone, so never put secrets in the payload.

## 2. Claims

Registered claims from RFC 7519, plus the ones OAuth's JWT access token profile (RFC 9068) requires:

| Claim | Meaning | Example |
| --- | --- | --- |
| `iss` | Issuer: who made it | `https://auth.example.com` |
| `sub` | Subject: who it is about. A user ID, or a client ID when no user is involved | `user-8812` |
| `aud` | Audience: who it is **for** | `https://tickets.example.com` |
| `exp` | Expiry, seconds since 1970 | `1797761500` |
| `nbf` | Not valid before | |
| `iat` | Issued at | `1797760600` |
| `jti` | Unique token ID, for replay checks and deny lists | `a1b2c3` |
| `client_id` | RFC 9068: which OAuth client it was issued to | `ticket-ui` |
| `scope` | RFC 9068: space-separated permissions | `tickets:read` |

RFC 9068 also sets `typ` to `at+jwt` for access tokens, so an API can tell an access token from an ID token that happens to be signed by the same server.

## 3. The validation checklist

Combined from RFC 9068 section 4, RFC 8725 (JWT best practices) and OpenID Connect. Any failure means reject with `401` and `error="invalid_token"`.

| # | Check | Stops |
| --- | --- | --- |
| 1 | `alg` is on **your** allow-list (for example only `ES256`). Never accept `none` | Algorithm confusion: an attacker switches `RS256` to `HS256` and signs with the **public** key as if it were an HMAC secret |
| 2 | `typ` is `at+jwt` (if your server issues RFC 9068 tokens) | An ID token or other JWT being accepted as an access token |
| 3 | Signature verifies with the JWKS key matching `kid`, fetched from the expected issuer's `jwks_uri` only | Forged or edited tokens |
| 4 | `iss` equals the expected issuer exactly | Tokens from another authorisation server |
| 5 | `aud` contains **this** API's identifier | A token for another service replayed here |
| 6 | `exp` is in the future (allow about a minute of clock skew), `nbf` not in the future | Leaked old tokens |
| 7 | `scope` (or roles) covers this operation; otherwise `403` with `error="insufficient_scope"` | Over-reach |
| 8 | Your own rules: tenant claim matches the tenant in the URL, user not disabled | Cross-tenant access |

**Use a library** (PyJWT, `jose`, Nimbus, `jsonwebtoken`), but **pass it the algorithms, issuer and audience yourself**: libraries can only check what you tell them to. Never decode a JWT without verifying and then trust the claims.

## 4. JWT vs opaque tokens

An **opaque token** is a random string with no meaning to the API. The API asks the authorisation server about it through **token introspection** (RFC 7662): `POST /introspect token=...` returns `{"active": true, "sub": ..., "scope": ..., "exp": ...}`.

| | Self-contained JWT | Opaque + introspection |
| --- | --- | --- |
| Check cost | Local signature check, microseconds, no network | A network call per request (cache it briefly) |
| Revocation | Valid until `exp` | Instant: the server answers `active: false` |
| Privacy | Claims readable by anyone holding the token | Nothing to read |
| Size | Hundreds of bytes in every request | Short |
| Coupling | API needs the JWKS | API needs a client credential for introspection |

## 5. Taking a token back

| Tool | How |
| --- | --- |
| **Short access-token lifetime** (5 to 60 minutes) | The main defence for JWTs: a stolen one dies soon |
| **Refresh tokens** ([note 5](./05-grant-types.md)) | Long-lived, but checked by the authorisation server at every use, so revoking them works |
| **Revocation endpoint** (RFC 7009) | The client says "I am done with this token" (logout). Affects refresh tokens and opaque tokens immediately |
| **Deny list of `jti`** | For urgent JWT revocation; every API checks a shared list, which brings back the lookup you were avoiding |
| **Key rotation** | The nuclear option: rotate the signing key and every token signed with the old key fails |

The usual design: short-lived JWT access tokens checked locally, long-lived refresh tokens checked centrally.

## Worked example: five tokens, one validator

Run with PyJWT 2.15 and `cryptography` on 2026-12-22. The authorisation server signs with an ES256 private key; the tickets API holds only the public key.

```python
import time, jwt, base64, json
from cryptography.hazmat.primitives.asymmetric import ec

key = ec.generate_private_key(ec.SECP256R1())        # the authorisation server's private key
pub = key.public_key()                                 # what every API gets from the JWKS
now = int(time.time())
claims = {"iss": "https://auth.example.com", "sub": "user-8812", "aud": "https://tickets.example.com",
          "client_id": "ticket-ui", "scope": "tickets:read", "iat": now, "exp": now + 900, "jti": "a1b2c3"}
token = jwt.encode(claims, key, algorithm="ES256", headers={"kid": "2026-12", "typ": "at+jwt"})

def check(tok, audience="https://tickets.example.com", algorithms=("ES256",)):
    try:
        c = jwt.decode(tok, pub, algorithms=list(algorithms), audience=audience,
                       issuer="https://auth.example.com",
                       options={"require": ["exp", "iss", "aud", "sub"]})
        return "OK, scope=" + c["scope"]
    except jwt.PyJWTError as e:
        return f"{type(e).__name__}: {e}"

print(check(token))                                            # good token
print(check(token, audience="https://billing.example.com"))    # replayed at another API
h, p, s = token.split(".")
payload = json.loads(base64.urlsafe_b64decode(p + "=="))
payload["scope"] = "tickets:write"                             # attacker edits the payload
p2 = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=").decode()
print(check(f"{h}.{p2}.{s}"))
old = jwt.encode({**claims, "exp": now - 60}, key, algorithm="ES256")
print(check(old))                                              # expired
print(check(token, algorithms=("HS256",)))                     # algorithm not on the allow-list
```

Output:

```text
OK, scope=tickets:read
InvalidAudienceError: Audience doesn't match
InvalidSignatureError: Signature verification failed
ExpiredSignatureError: Signature has expired
InvalidAlgorithmError: The specified alg value is not allowed
```

PyJWT does not check `typ` for you; read it with `jwt.get_unverified_header(token)` and compare it yourself.

**Interview line:** "My API trusts a JWT only after it checks the algorithm against an allow-list, the signature against the issuer's JWKS by `kid`, then `iss`, `aud`, `exp` and the scope for this operation. I keep access tokens short-lived because a JWT can't be recalled, and put revocation on the refresh token."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Can anyone read a JWT's payload? | Yes. It is signed, not encrypted |
| What is `aud` for? | So a token minted for one API can't be replayed at another |
| What is the `alg: none` attack? | A token with no signature that a careless library accepts. Fix: an algorithm allow-list |
| What is algorithm confusion? | Switching RS256 to HS256 so the public key is used as an HMAC secret |
| JWT vs opaque token? | JWT: checked locally, can't be revoked early. Opaque: introspected, revoked instantly |
| How do you revoke a JWT? | You mostly don't: keep it short and revoke the refresh token. For emergencies, a `jti` deny list or key rotation |
| What does `kid` do? | Picks which key in the JWKS verifies the signature, so keys can rotate |
| What does `typ: at+jwt` prevent? | An ID token being accepted as an access token |

## Sources

- [RFC 7519, JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519), IETF: registered claims.
- [RFC 7515, JSON Web Signature](https://www.rfc-editor.org/rfc/rfc7515), IETF.
- [RFC 8725, JSON Web Token Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725.html), IETF, February 2020 (BCP 225): algorithm allow-lists, audience, explicit typing, weak HMAC keys.
- [RFC 9068, JWT Profile for OAuth 2.0 Access Tokens](https://www.rfc-editor.org/rfc/rfc9068.html), IETF, October 2021: `at+jwt`, required claims, the resource server's validation steps.
- [RFC 7662, Token Introspection](https://www.rfc-editor.org/rfc/rfc7662), IETF.
- [RFC 7009, Token Revocation](https://www.rfc-editor.org/rfc/rfc7009), IETF.
- Added by me: the comparison tables and the PyJWT example (output above is from a real run).

---

**Next: [OAuth: the problem, roles and tokens](./04-oauth-roles-and-tokens.md)**

[Up one level](./README.md) · [System design](../README.md)
