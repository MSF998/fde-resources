# Sessions, cookies and CSRF: how a web app remembers who you are

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for the rest of this branch.
**Read first:** [Networking, HTTP and services](../02-networking-and-http.md) (status codes, services and access tokens), [HTTP](../../backend/http.md) (the `Cookie` and `Set-Cookie` headers), [Scaling servers and load balancing](../03-scaling-and-load-balancing.md) (sticky sessions)

*Question this note answers: HTTP forgets you after every request, so how does a site keep you logged in, and what attacks does that open up?*

## Why it matters to me

Every OAuth flow starts and ends in a browser that already has cookies, and the strongest advice for single-page apps in 2026 (the backend-for-frontend pattern in [note 7](./07-attacks-and-mitigations.md)) is "keep the tokens on the server and give the browser a cookie". CSRF is also why OAuth has a `state` parameter. If I can't explain cookies and CSRF, I can't explain why OAuth looks the way it does. My FDE prep notes list SSO and OAuth as a gap; this is the floor under that gap.

## 1. Authentication vs authorisation

| Word | Question | Example | Fails with |
| --- | --- | --- | --- |
| **Authentication** (authn) | Who are you? | Password, passkey, one-time code, company single sign-on | `401 Unauthorized` (the name is historical: it means "not authenticated") |
| **Authorisation** (authz) | What may you do? | "This user may read tickets but not close them" | `403 Forbidden` |

Authentication happens once per login. Authorisation happens on **every** request. Everything below is about carrying the result of one login across many requests.

## 2. HTTP is stateless, so something must carry state

Each HTTP request stands alone. After you log in, the next request carries nothing that says so unless the client sends it. Two ways to carry it:

| Approach | What the client holds | What the server keeps | Revoke a login | Scale out |
| --- | --- | --- | --- | --- |
| **Server-side session** | A random **session ID** in a cookie | A row in a session store: `sid → user, expiry, roles` | Delete the row: instant | Every server must reach the same store (Redis), or the load balancer uses sticky sessions |
| **Self-contained token** | A signed token (often a JWT, [note 3](./03-jwts-and-token-validation.md)) holding user, expiry, permissions | Only the key to check the signature | Hard: the token is valid until it expires, unless you add a deny list | Any server can check it alone |

Neither is "better". Sessions are simple and revocable; tokens avoid a lookup on every request and cross service boundaries. OAuth access tokens are the token kind; the cookie session usually sits in front of them in a web app.

**Interview line:** "A session ID is a pointer to state on the server; a JWT carries the state itself. Pointers revoke instantly but need a shared store; self-contained tokens scale without a lookup but live until they expire, so I keep them short."

## 3. Cookies and their attributes

A cookie is a name and value the server sets with `Set-Cookie` and the browser sends back automatically with `Cookie` on later requests to that site. "Automatically" is both the convenience and the danger.

| Attribute | Effect | Use for a session cookie |
| --- | --- | --- |
| `Secure` | Only sent over HTTPS | Always |
| `HttpOnly` | JavaScript cannot read it (`document.cookie` won't show it) | Always: limits what an XSS script can steal |
| `SameSite=Strict` | Only sent on requests that start from the same site | Best for auth cookies when cross-site links needn't land logged in |
| `SameSite=Lax` | Also sent when the user **navigates** to the site from another site (a top-level GET) | The usual compromise. Some browsers apply Lax when no `SameSite` is set |
| `SameSite=None` | Sent on cross-site requests too; requires `Secure` | Only for cookies that must work inside other sites (embedded widgets) |
| `Domain` | Omitted: this host only. Set: this host **and its subdomains** | Omit it, so `evil.example.com` never receives the cookie |
| `Path` | Only sent for matching paths | `/`. MDN warns it is not a security measure |
| `Max-Age` / `Expires` | Lifetime. Neither set means a "session cookie" that dies when the browser session ends | Match the session timeout |
| `__Host-` name prefix | Browser rejects the cookie unless `Secure`, no `Domain`, `Path=/` | Use it: guarantees the cookie belongs to this exact host |

```http
Set-Cookie: __Host-sid=a3fWa9Xk2; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=1800
```

Two more rules from MDN: put an **opaque ID** in the cookie, not data, and **issue a new session ID at every login** (otherwise an attacker who planted a known ID before you logged in shares your session: **session fixation**).

## 4. CSRF: the attack that automatic cookies enable

**Cross-site request forgery.** You are logged in to `bank.example`. You open `evil.example`, which contains:

```html
<form action="https://bank.example/transfer" method="POST">
  <input name="to" value="attacker"><input name="amount" value="50000">
</form>
<script>document.forms[0].submit()</script>
```

The browser sends the POST **with your bank cookie attached**, because cookies go with every request to their site. The bank sees a valid session and moves the money. The attacker never saw your cookie; they borrowed your browser.

Defences, strongest together:

| Defence | How it stops CSRF |
| --- | --- |
| `SameSite=Lax` or `Strict` on the session cookie | The cross-site POST arrives without the cookie |
| **CSRF token** | The server puts a random value in each form (or a header the page's JavaScript adds). `evil.example` can't read it, so its forged request lacks it |
| Check `Origin` / `Sec-Fetch-Site` headers | Reject state-changing requests that came from another site |
| Never change state on GET | Lax still sends cookies on top-level GET navigations |

**The OAuth connection:** the redirect back from the authorisation server is a GET to your callback, and an attacker can forge one. OAuth's `state` parameter is a CSRF token for that redirect, and PKCE does the same job more strongly ([note 5](./05-grant-types.md), [note 7](./07-attacks-and-mitigations.md)).

## 5. XSS, and why it beats every cookie rule

**Cross-site scripting** is attacker JavaScript running inside your own page (a comment field that renders `<script>`). That script runs with your page's full rights: it can call your APIs, and those calls carry the cookie even though `HttpOnly` stops the script reading it. `HttpOnly` limits **theft** (the attacker can't take the session away and use it later); it does not stop **use** while the page is open. Anything in `localStorage` or a JavaScript variable, including an OAuth access token, can be both read and sent to the attacker. That is the main reason [note 7](./07-attacks-and-mitigations.md) prefers tokens kept on a server.

**CORS** is not authentication. It is the browser's rule for when a script on one site may **read** a response from another. It does not stop the forged form above from being **sent**.

## 6. Why "just give the app your password" is wrong

Before OAuth, a photo-printing site that wanted your photos from another site asked for your password there. Then the printing site:

- holds a credential that opens **everything** in your account, not just photos;
- keeps it as long as it likes, and you can only revoke it by changing your password, which breaks every other app too;
- becomes a breach target that leaks your password.

OAuth's whole design ([note 4](./04-oauth-roles-and-tokens.md)) is the answer: you log in at the photo site yourself, and the printing site gets a **limited, revocable, expiring** token instead of your password.

## Worked example: a login and a forged request

```http
POST /login HTTP/1.1
Host: tickets.example.com
Content-Type: application/x-www-form-urlencoded

email=msf%40example.com&password=...

HTTP/1.1 303 See Other
Location: /dashboard
Set-Cookie: __Host-sid=Q2x9...; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=1800
```

The server stores `Q2x9... → user 8812, expires 10:30` in Redis, so any of its three web servers can look it up. A later `GET /tickets` carries `Cookie: __Host-sid=Q2x9...`; the server finds the row and returns the user's tickets. A form on `evil.example` that POSTs to `/tickets/42/close` arrives with **no cookie** (Lax blocks cross-site POSTs) and gets `401`. If the cookie had `SameSite=None`, the CSRF token check would still reject it.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| 401 vs 403? | 401: not authenticated (no or bad credentials). 403: authenticated but not allowed |
| Session ID vs JWT? | Session ID points to server state and revokes instantly. A JWT carries the state and lives until it expires |
| What does `HttpOnly` stop? | Scripts reading the cookie. Not scripts using it while the page is open |
| What does `SameSite=Lax` allow? | Cookies on same-site requests and on top-level navigations (GET) from other sites |
| What is CSRF? | Another site makes your browser send a request that carries your cookies |
| What is session fixation, and the fix? | An attacker plants a session ID before you log in. Issue a new ID at login |
| Does CORS stop CSRF? | No. CORS controls reading responses, not sending requests |
| Which OAuth parameter is a CSRF token? | `state` (and PKCE gives the same protection) |

## Sources

- [Using HTTP cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies), MDN: attributes, `SameSite` values, prefixes, session fixation advice.
- [RFC 6749 section 10.12, Cross-Site Request Forgery](https://www.rfc-editor.org/rfc/rfc6749#section-10.12), IETF: why OAuth's redirect needs `state`.
- [RFC 9700, OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html), IETF, January 2025: CSRF protection is a MUST for OAuth clients.
- Added by me: the sessions vs tokens table, the bank and ticket examples.

---

**Next: [Hashes, signatures and TLS](./02-hashes-signatures-and-tls.md)**

[Up one level](./README.md) · [System design](../README.md)
