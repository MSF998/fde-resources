# Live updates: polling, SSE and WebSockets

Short polling, long polling, server sent events and WebSockets, and when each is worth it.

**You are here:** stage 8 of 10 in the [system design path](./README.md#the-path). Before: [Queues, streams and background work](./07-queues-and-streams.md). Next: [Availability and resilience](./09-availability-and-resilience.md).

```mermaid
flowchart TD
    A{Does the server need to push?} -->|no| S[Request and response, or short polling]
    A -->|next change only| L[Long polling]
    A -->|one way stream| E[Server sent events]
    A -->|both ways| W[WebSocket]
```

## 1. The patterns

REST is a style for designing endpoints. The generic name for calling a procedure on a server is RPC (not the same as gRPC). Beyond plain request and response there are other patterns.

```mermaid
flowchart TD
    Q[How should the client get updates?] --> A{Does the server need to push?}
    A -->|no, status check| B[Short polling]
    A -->|wait for next change| C[Long polling]
    A -->|server only pushes| D[Server sent events]
    A -->|both sides send| E[WebSocket]
```

| Pattern | How it works | Good for | Cost |
| --- | --- | --- | --- |
| Request and response | Client asks, server answers | Most APIs | |
| **Short polling** | Client repeats the request every N seconds | Job status (starting an EC2 instance), live score | Many redundant requests. 1M users at 10 s is 6M requests a minute for nothing |
| **Long polling** | Server holds the request until something changes, then replies | Next ball of a match, slow status changes | Fewer requests, but the server loops and holds connections. You write it yourself. Lost if the server dies, so the client retries |
| **WebSocket** | One persistent bi-directional TCP connection (its own protocol, `ws` and `wss`; it starts as an HTTP request that is upgraded) | Chat, multiplayer games, live reactions | Persistent connections are expensive to hold and scale |
| **Server sent events** | One persistent one-way connection, server pushes | Stock tickers, deployment log streaming, remote terminal output | Very light. Client cannot send, only connect. About 20 lines to build |

Other points:
- WebSocket and SSE are for browsers and devices, not server to server.
- Behind a load balancer, WebSocket needs a sticky connection. If the load balancer or server dies, the client reconnects to whatever is up. Reconnecting about 1000 clients at once is not a problem.
- The link between the app and the database is a persistent TCP connection too, but with the database's own wire protocol (MySQL, Postgres, Redis RESP). The drivers' "dialects" implement it.
- **Push notifications** (Google or Apple services) are different again, with different delivery guarantees. A calendar app "mimics" push by generating a local notification itself. Managed services such as OneSignal hide this.
- Stock ticker example: filtering server side is over-engineering. 10,000 prices at 4 bytes is about 40 KB a second. Send everything and filter on the client.
- HTTP, WebSocket, SSE and MQTT are protocols on top of a transport. WebSocket runs over TCP (or over HTTP/2 and HTTP/3 streams); newer options such as WebTransport run over QUIC.

**Interview line:** "I choose the lightest pattern that gives the experience needed. Status checks use polling, one way streams use server sent events, and only two way real time features justify the cost of WebSockets."

## 2. WebSockets in more detail

**WebSockets**

- Bidirectional communication over a long-lived TCP connection. The client opens the connection once, and after that the server can push data without being asked, with no per-message handshake overhead.
- Contrast with HTTP/1.1 short polling: the client repeatedly asks "any new message?", which is expensive and slow.
- Use for real-time, low-latency features: chat, live likes on a stream, stock tickers.
- Cost: persistent connections load the server and are harder to manage, so use them only when you need them.

## 3. Quick Q&A

| Question | Answer |
| --- | --- |
| How do I test WebSocket or SSE? | Test the logic that handles each message type, not the connection itself |
| HTTP vs WebSocket? | HTTP is client-initiated request/response; a WebSocket is persistent and lets the server push |
| Why not WebSockets everywhere? | Persistent connections are costly and hard to manage |
| Short polling vs long polling? | Short polling asks every N seconds. Long polling holds the request until something changes |
| Stock ticker: which pattern? | Server sent events, since data flows one way |
| What does a WebSocket need behind a load balancer? | A connection that stays on one server, and clients that reconnect |

## 4. Practice

- Write a hello world of each: short polling, long polling, WebSocket (Socket.IO) and server sent events.
- Build a chat app with Socket.IO.

## Notes

- **Source:** Arpit Bhayani, System Design Masterclass (session 2) and Arpit Bhayani, System Design for Beginners (lesson 21).
- **Updated:** 2026-12-21.
- **Corrected:** a session said WebSocket is not HTTP. It has its own framing, but the connection starts as an HTTP upgrade.
- **Corrected:** a session said persistent connections must use TCP. HTTP/3 and WebTransport use QUIC over UDP.
- **Added by me:** the last three Q&A rows.

**Next: [Availability and resilience](./09-availability-and-resilience.md)**, what happens when something breaks?

---

[Up one level](./README.md) · [Home](../README.md)
