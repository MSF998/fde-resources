# Networking, HTTP and services

What happens between a browser and your servers: names, layers, TCP and UDP, HTTP, proxies and services.

**You are here:** stage 2 of 10 in the [system design path](./README.md#the-path). Before: [How to approach system design](./01-how-to-approach.md). Next: [Scaling servers and load balancing](./03-scaling-and-load-balancing.md).

```mermaid
flowchart LR
    B[Browser] -->|name| DNS
    DNS -->|IP address| B
    B -->|HTTP over TCP or QUIC| P[Reverse proxy]
    P --> W[Web servers]
    W --> S[Services]
```

## 1. Client, server and DNS

- A browser (Chrome, Safari) or a native app is a client. It does not hold a site's files, so it sends a request to a server.
- The server returns a response: HTML, CSS and JavaScript to build the page, or JSON for a piece of it (for example the next posts in a news feed as you scroll).
- One server cannot serve billions of requests, which is why the rest of the diagram exists.

**DNS**

- DNS (domain name system) maps a human readable name like facebook.com to an IP address, because machines only use IP addresses.
- Big sites own many IP addresses (many servers), and DNS picks one using the request format and location.
- IPv4 has about 4.29 billion addresses (4.29 x 10^9) and ran short. IPv6 has about 3.4 x 10^38. DNS maintains both and returns the version the request asks for.
- Browser and DNS are the user side of the diagram. Everything after is the application owner's system.

**Web server**

- A web server (also called an application server, roughly interchangeable) runs application logic against a database. Logic is your code. The database holds the data, usually outside the server.
- It consumes four resources: storage (disk, long term), memory (RAM, short term and fast), processing (CPU runs the logic) and network speed.
- Traffic consumes these. To add capacity you scale.

## 2. Network layers

| Layer | Job |
| --- | --- |
| 7 Application | Protocol closest to the user, for example HTTP for a browser |
| 6 Presentation | Translation: encryption, decryption, compression (for example gzip) |
| 5 Session | Opens, keeps and closes the connection between two devices |
| 4 Transport | End to end delivery, splits data into segments |
| 3 Network | Communication between networks (inter network) |
| 2 Data link | Communication between devices on the same network (like a LAN) |
| 1 Physical | Bits (ones and zeros) over the cable |

A protocol is a set of rules for syntax, semantics, synchronisation and error recovery at a layer.

**TCP/IP model**

- Application (OSI 5 to 7 combined), Transport, Internet, Network access (OSI data link plus physical).
- IP handles addressing (where to send). TCP handles making sure everything arrives. The two protocols that matter for web design are TCP and UDP, both sitting on IP.

## 3. TCP and UDP

**TCP**

- Two way connection, data flows both ways (requests and responses). Data is split into chunks that may take different paths. The receiver asks again for any missing piece and puts the pieces back in order.
- **Three way handshake** with a random initial sequence number (ISN) on each side:
  1. Client sends SYN with its ISN, X.
  2. Server acknowledges X + 1 (ACK) and sends its own SYN with ISN Y.
  3. Client acknowledges Y + 1. The session is now established and data is tagged with these numbers so each side knows which session and order it belongs to.
- The connection closes only when all data has arrived. HTTP/1.1 and HTTP/2 run on TCP, because a web page that arrives with missing chunks of its JavaScript would not work.

**UDP**

- No handshake, no session. The client sends one request, then the server keeps sending data and does not care whether it arrives. No retransmission.
- Use it when speed matters more than completeness: live streaming, video streaming, VoIP. A small glitch is fine, being live is not negotiable.
- Rule of thumb: need guaranteed data, use TCP. Need speed and can lose some data, use UDP. Most web systems use TCP.

|  | TCP | UDP |
| --- | --- | --- |
| Connection | Yes (handshake) | No |
| Delivery guaranteed | Yes, with retransmission | No |
| Speed and overhead | Slower, more overhead | Faster, lighter |
| Typical use | HTTP, HTTPS, web pages, files | Live streaming, VoIP |

**Worth knowing about TCP**

- A client asks, a server does the work. They talk over the network, mostly using TCP (reliable: retransmission, ordering); UDP is used for few, specialized cases.
- TCP facts to know:
  - Setup takes a three-way handshake (client sends, server acknowledges, client confirms), so there is a full round trip before any data, which is expensive for far-apart machines. Teardown takes a two-way exchange.
  - TCP does not close the connection after one request and response. It stays open until either side closes it or the network breaks.
  - TCP doesn't care what the bytes mean. The client and server must agree on a format.
- HTTP is just that agreed format (request line, headers, body; response likewise). You can define your own format: Redis uses its own protocol, and a toy key-value store could use `GET key\n`.

**Interview line:** "TCP when delivery must be complete and ordered (web pages, APIs), UDP when low delay beats completeness (live video, voice)."

## 4. HTTP and its versions

HTTP is an agreed message format (method, path, headers, body, and a status code in the reply) on top of a transport. You can define your own instead: Redis has its own protocol.

| Version | Runs on | What it changed |
| --- | --- | --- |
| HTTP/1.1 | TCP | Connections are **persistent by default** and reused. `Connection: close` ends one. Requests on one connection are answered one at a time |
| HTTP/2 | TCP | Many requests share one connection at once (multiplexing), and headers are compressed |
| HTTP/3 | QUIC, which runs on UDP | Same ideas, and one lost packet no longer stalls every other request. Faster connection setup |

Common status codes: 200 OK, 201 created, 301 and 302 redirect, 400 bad request, 401 not logged in, 403 not allowed, 404 not found, 429 too many requests, 500 server error, 503 unavailable.

**Interview line:** "TCP gives reliable ordered delivery and HTTP is the message format on top. I reuse connections, because setting one up costs a round trip before any data moves, and I know HTTP/3 runs on QUIC over UDP rather than TCP."

## 5. Proxies

- **Forward proxy**: sits on the client side between clients and the internet. Servers see requests coming from the proxy, not the client. It can hide client details, modify requests and block sites (companies and schools use it).
- **Reverse proxy**: sits on your side, in front of your servers. The internet sees only the proxy, so it hides server details, and it can also cache responses and add security.
- Many load balancers are reverse proxies (nginx is the example). A reverse proxy also helps with a single server (caching, hiding the server), while a load balancer only makes sense with several servers.

**Interview line:** "TCP when delivery must be complete and ordered (the web, APIs), UDP when low latency beats completeness (live video, VoIP). I put a reverse proxy such as nginx in front of the servers to balance load, cache and hide the backend."

## 6. Services and access tokens

- A service is a self-contained deliverable system that does one thing well (one domain), like a small project of its own. A system built as a composition of such services is a microservice architecture.
- Facebook example: authentication, news feed, messenger, communities are separate features that can each become their own service.
- Each service is built from the same parts as the main diagram (load balancer, web servers, database, cache, job queue and job servers where needed).
- Benefits: teams focus on one domain, services scale and improve independently, and other services can rely on them. Authentication is almost always its own service.

**Access token flow**

1. Browser sends a login request. Load balancer sends it to a web server, which routes it to the authentication service (email and password checked against a users database).
2. The authentication service returns an access token. The browser stores it.
3. Every later request (for example get posts) carries the token. The web server asks the authentication service to verify it. The token may be returned with permissions attached.
4. Only then does the web server pass the request to the news feed service, which returns the posts for that user. User A cannot read user B's data because the token says what they may access.

**Interview line:** "I split features by domain into services, keep authentication as its own service, and pass a token that carries what the caller may access."

**Go deeper:** the [Authentication and OAuth branch](./auth/) explains what that token is (a JWT), how a client gets one without your password (OAuth), and how login works on top (OpenID Connect).

## 7. Quick Q&A

| Question | Answer |
| --- | --- |
| What happens when you type facebook.com? | DNS maps the name to an IP (nearest edge if there is a CDN), the browser sends a request to the load balancer, a web server runs the logic against the database or cache, and returns HTML, CSS and JS or JSON. |
| Explain the TCP handshake. | Client SYN with ISN x, server ACK x+1 and SYN with ISN y, client ACK y+1. Then data flows with those numbers. |
| TCP vs UDP? | TCP: handshake, ordered, guaranteed, retransmits (web, APIs). UDP: no connection, no guarantee, faster (live video, VoIP). |
| Forward vs reverse proxy? | Forward sits in front of clients and hides them. Reverse sits in front of servers and hides them, caches and often acts as the load balancer (nginx). |
| What is a service and why split by domain? | A self-contained system for one domain (auth, news feed). Teams and scaling are independent, and services reuse each other, for example auth verifying access tokens. |
| How does an access token flow work? | Login goes to the auth service, which returns a token. Each request carries it, the web server has auth verify it (with permissions) and then calls the target service. |
| Does TCP close after one response? | No, only when either side closes or the network breaks |
| Is HTTP required over TCP? | No, any agreed format works (Redis has its own) |
| What changed in HTTP/2 and HTTP/3? | HTTP/2 multiplexes requests on one TCP connection. HTTP/3 does it over QUIC on UDP |

## Notes

- **Source:** Zero To Mastery, System Design + Architecture, part 1 and Arpit Bhayani, System Design for Beginners (lesson 21).
- **Updated:** 2026-12-21.
- **Corrected:** the course said a server may close an HTTP/1.1 connection after each response unless asked to keep it alive. In HTTP/1.1 connections are persistent by default (RFC 9112).
- **Corrected:** TCP teardown is usually four segments, not a two-way exchange.
- **Corrected:** the notes said HTTP runs on TCP. HTTP/3 runs on QUIC over UDP.
- **Added by me:** the HTTP version table and status codes.
- **Docs:** [RFC 9112, HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.html), [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html)

**Next: [Scaling servers and load balancing](./03-scaling-and-load-balancing.md)**, one server is not enough. What now?

---

[Up one level](./README.md) · [Home](../README.md)
