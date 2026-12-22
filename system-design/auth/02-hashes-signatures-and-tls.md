# Hashes, signatures and TLS: the crypto OAuth assumes you know

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for the rest of this branch.
**Read first:** [Sessions, cookies and CSRF](./01-sessions-cookies-and-csrf.md), [Networking: network layers and TCP](../02-networking-and-http.md#2-network-layers)

*Question this note answers: when an OAuth spec says "base64url", "SHA-256", "signed with RS256", "JWKS" or "mutual TLS", what is actually happening, without the maths?*

## Why it matters to me

PKCE is a hash. A JWT is a base64url string with a signature. A JWKS is a list of public keys. DPoP and mTLS are about proving you hold a private key. Every one of those words appears in the next five notes, and an interviewer who asks "why can't an attacker just edit the JWT?" wants the answer in this note.

## 1. Four operations people mix up

| Operation | Reversible? | Needs a key? | Gives you | OAuth example |
| --- | --- | --- | --- | --- |
| **Encoding** (base64url) | Yes, by anyone | No | Text that is safe in a URL or header. **No secrecy at all** | Every part of a JWT, the PKCE challenge |
| **Hashing** (SHA-256) | No | No | A fixed-size fingerprint. Same input, same output; any change, a totally different output | PKCE `code_challenge`, the `ath` claim in DPoP |
| **Encryption** (AES, RSA-OAEP) | Yes, with the key | Yes | Secrecy | TLS traffic, encrypted JWTs (JWE, rare) |
| **Signing** (HMAC, RSA, ECDSA) | Not the point: anyone can read the message | Yes | Proof of **who** made it and that **nothing changed** | The JWT signature, `private_key_jwt` client authentication |

The trap: a JWT looks scrambled, but it is only encoded. Anyone can decode it and read every claim. The signature stops changes, not reading.

**base64url** is base64 with `-` and `_` instead of `+` and `/`, and with the trailing `=` padding removed, so the result can sit in a URL. `{"alg":"HS256","typ":"JWT"}` encodes to `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9`. Every JWT you see starts with `eyJ` because `{"` always encodes to that.

## 2. Hashes: one-way fingerprints

A cryptographic hash such as **SHA-256** maps any input to 256 bits, and:

- you can't work back from the hash to the input (**pre-image resistance**);
- you can't find two inputs with the same hash (**collision resistance**);
- one changed character changes the whole output.

```text
SHA-256("hello") = 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
SHA-256("hellp") = fdd7585e08c4e2afd71dcabdb4636c89d557a3f42db9e2040c8bbd1708aa4ce7
```

**PKCE in one line:** the client sends the **hash** of a secret at the start and reveals the **secret** at the end. Whoever intercepts the start can't compute the secret, so only the real client can finish ([note 5](./05-grant-types.md)).

Plain SHA-256 is **not** for passwords: it is too fast, so guessing billions per second is cheap. Passwords use slow, salted hashes (Argon2, bcrypt, scrypt). That is a database design point, not an OAuth one, but interviewers like it.

## 3. Signatures: HMAC vs public-key

| | HMAC (symmetric) | Digital signature (asymmetric) |
| --- | --- | --- |
| Keys | **One shared secret** | A **private key** that signs, a **public key** that checks |
| Who can sign | Anyone holding the secret | Only the private-key holder |
| Who can check | Anyone holding the same secret, so checkers can also forge | Anyone with the public key, and checkers **cannot** forge |
| JWT names | `HS256` | `RS256` (RSA), `ES256` (elliptic curve), `EdDSA` |
| Fits when | One service signs and checks its own tokens | One authorisation server signs; many APIs check |

That last row is why OAuth access tokens are usually `RS256` or `ES256`: the authorisation server keeps the private key, and every resource server downloads the public keys. If they shared an HMAC secret, any API that was breached could mint tokens for all the others.

**JWK and JWKS.** A **JSON Web Key** is a public key written as JSON. A **JWKS** (key set) is `{"keys": [...]}`, published at a URL the authorisation server lists as `jwks_uri`. Each key has a `kid` (key ID); a JWT's header names the `kid` that signed it. To **rotate** keys the server publishes the new key, starts signing with it, and removes the old one only after every token it signed has expired. APIs cache the JWKS and refetch when they meet an unknown `kid`.

## 4. TLS: what HTTPS actually guarantees

**TLS** (Transport Layer Security; TLS 1.3 is RFC 8446) runs between TCP and HTTP and gives three things:

1. **Confidentiality:** nobody on the network can read the traffic, so a bearer token in a header is safe in transit.
2. **Integrity:** nobody can change it in transit.
3. **Server authentication:** the server shows a **certificate**, its public key signed by a certificate authority (CA) the client trusts, for that hostname. This is how you know `auth.example.com` is really it.

TLS 1.3 needs one round trip to set up (TLS 1.2 needed two), then encrypts everything with fast symmetric keys agreed during the handshake.

| Term | Meaning |
| --- | --- |
| **TLS termination** | A load balancer or reverse proxy decrypts TLS and forwards plain HTTP inside your network ([network basics for security](../../ai-engineering/safety/network-basics-for-security.md#3-reverse-proxy-and-tls-termination)) |
| **Mutual TLS (mTLS)** | The **client** also shows a certificate, so the server knows which client is calling. OAuth uses it for client authentication and to bind tokens to a client (RFC 8705) |
| **Bearer token** | "Whoever holds it can use it", like cash. Only safe because TLS hides it in transit |
| **Sender-constrained token** | Bound to a key the client holds, so a stolen copy is useless without the key (mTLS, or DPoP in [note 7](./07-attacks-and-mitigations.md)) |

OAuth's security rests on TLS: RFC 9700 says authorisation responses must never travel over unencrypted connections, and redirect URIs must be `https`, except loopback addresses for native apps.

## Worked example: what an attacker can and can't do to a signed token

A service issues `header.payload.signature` where the payload is `{"sub":"8812","role":"agent"}` and the signature is `HMAC-SHA256(secret, header.payload)`.

1. The attacker decodes the payload: easy, it is only base64url. **Reading is not prevented.**
2. They change `"role":"agent"` to `"role":"admin"` and re-encode. The service recomputes the HMAC over the new payload with its secret; it no longer matches the signature. **Rejected.**
3. They try to make a new signature: they don't have the secret. With `RS256` they would need the authorisation server's private key, which never leaves it.
4. They copy the whole, unchanged token and replay it from their own machine. **This works** for a bearer token until it expires. Defences: short lifetimes, and sender-constrained tokens.

```python
import hashlib, hmac
print(hmac.new(b"server-secret", b"user=8812;role=agent", hashlib.sha256).hexdigest())
# 8e0c83acf5f98abb20e2b277e302dd7d4e438b39a064fa5c583912c9073c21a1
```

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Is base64url encryption? | No. Anyone can decode it |
| Hash vs signature? | A hash is a keyless fingerprint. A signature uses a key, so it proves who made the data |
| HS256 vs RS256? | HS256: one shared secret, checkers can forge. RS256: private key signs, public key checks |
| What is a JWKS? | The authorisation server's public keys as JSON at `jwks_uri`, chosen by `kid` |
| What three things does TLS give? | Confidentiality, integrity, server authentication |
| What is mTLS? | The client also presents a certificate |
| Bearer vs sender-constrained token? | Bearer: anyone holding it can use it. Sender-constrained: needs the client's private key too |
| Why not SHA-256 for passwords? | Too fast to guess against. Use Argon2 or bcrypt |

## Sources

- [RFC 4648 section 5](https://www.rfc-editor.org/rfc/rfc4648#section-5), IETF: base64url.
- [RFC 2104, HMAC](https://www.rfc-editor.org/rfc/rfc2104), IETF.
- [RFC 7517, JSON Web Key](https://www.rfc-editor.org/rfc/rfc7517), IETF: JWK, JWK Set, `kid`.
- [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446), IETF.
- [RFC 8705, OAuth 2.0 Mutual-TLS](https://www.rfc-editor.org/rfc/rfc8705), IETF.
- [RFC 9700 section 2.6](https://www.rfc-editor.org/rfc/rfc9700.html), IETF: TLS and redirect URI rules for OAuth.
- Added by me: the four-operation table, the hash and HMAC outputs (computed with Python's `hashlib` and `hmac`).

---

**Next: [JWTs and token validation](./03-jwts-and-token-validation.md)**

[Up one level](./README.md) · [System design](../README.md)
