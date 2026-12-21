# Case study: Real-time abuse masker

**You are here:** case study 5 of 12 in the [system design path](../README.md#the-path). Before: [Notification service](./04-notification-service.md). Next: [Tinder-style feed](./06-tinder-feed.md).

**Diagram: Real-time abuse masker**

```mermaid
flowchart LR
    V[Viewers] <-->|WebSocket| S["Stream server<br/>trie in memory"]
    A[Admin UI] --> F[(Word list in S3)]
    F -->|loaded at boot| S
```

**Reuse:** not everything needs to be a service.

**Problem:** a live stream served by one server, with a chat box. Abusive words in chat messages must be masked in real time (replaced with stars, or deleted). The point of the source: not everything needs to be a service.

**Chat mechanics:** viewers connect to the server over WebSockets, usually through Socket.IO (a library on top of the WebSocket protocol). A Socket.IO room is the live stream; a message sent in a room is broadcast to everyone in it. The masking logic runs on the server before broadcasting.

**Abuse dictionary:** a text file with one word per line, stored in S3 and downloaded by the live stream server when it boots.

**Matching approaches**

1. Set lookup: split the message into tokens, check each token in a hash set, mask on a hit, join. Simple, but it builds a token list and does a string lookup for every word, which is wasteful for real-time work.
2. Trie (better): load the abuse words into a trie. Walk the message character by character while walking the trie node by node; on a mismatch or a non-letter, reset to the trie root. A word that ends on a terminal node is replaced with stars while building the output string. Total cost is O(n) in the message length, which is the best possible. (My caveat: the source's simple walk matches whole words; handling a bad word embedded inside a longer word is a design choice.)

**Architecture decisions**

- No databases offer a trie, so there is nothing to "look up" in a store.
- Poor design: an abuse-masking service called over HTTP for each message. The comparison takes microseconds, while a network call adds milliseconds of latency per message, even on a reused connection.
- Better: keep the trie in the live stream server's memory. At boot, download the abuse list from S3 once (about 5,000 lines is tiny), build the trie, then serve with no network calls in the message path. It's a library, not a service.
- Updating the list: a small admin UI that loads the S3 file into a text box and saves it back. The live stream server picks up the change the next time it boots (restart or reload needed; the source does not describe hot reload).

**Exercise from the source:** build a Socket.IO chat room, host the abuse list somewhere (e.g. GitHub), download it at startup, build a trie, and write the O(n) masking function.

**Interview line:** "I keep the abuse dictionary in an in-memory trie loaded from S3 at boot, so masking is an O(n) pass on the server with no network call. A separate masking service would add more latency than the comparison costs."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| How do chat messages reach all viewers? | Socket.IO rooms over WebSocket connections |
| Why a trie instead of a set? | A single O(n) pass with no tokenizing or per-word string lookups |
| Where is the dictionary stored? | A text file in S3, loaded into memory at server boot |
| Why not a masking service? | A network call costs far more than the in-memory match |
| How is the list updated? | An admin UI edits the S3 file; servers reload on boot |
| Is a database needed for the trie? | No, none provides one; keep it in process memory |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 29).
- **Updated:** 2026-12-21.

**Next: [Tinder-style feed](./06-tinder-feed.md)**, location queries and no repeats.

---

[Up one level](./README.md) · [Home](../../README.md)
