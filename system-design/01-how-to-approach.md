# How to approach system design

What system design is, the steps to follow, and the test for when a design is good enough.

**You are here:** stage 1 of 10 in the [system design path](./README.md#the-path). Next: [Networking, HTTP and services](./02-networking-and-http.md).

```mermaid
flowchart LR
    R[Requirements and scale] --> C[Components]
    C --> D[Decide for each:<br/>storage, scaling, async, communication]
    D --> T[Test: failures and bottlenecks]
    T -->|gap found| C
```

## 1. What it is and how to start

**Diagram: The process**

```mermaid
flowchart TD
    A["1. Requirements and scale"] --> B["2. Estimate size and load"]
    B --> C["3. Split into components"]
    C --> D["4. For each component decide:<br/>storage, scaling and fault tolerance,<br/>async work, communication"]
    D --> E{"Is each responsibility clear<br/>and exclusive?"}
    E -- no --> C
    E -- yes --> F{"Any single point of failure<br/>or part that cannot scale?"}
    F -- yes --> D
    F -- no --> G["Done. Explain the trade-offs"]
```

**What system design is**

- You have requirements and need to build a product. You decide the architecture (databases, API servers, CDN), the components inside each module (web server, database, cache) and the modules (e.g. authentication inside Facebook), and how they interact.
- It is what product development at a company looks like day to day, and it takes up more of your time as you grow from engineer to senior to tech lead.
- It trains you to split a big problem into small solvable ones, and to think about fault tolerance and availability.

**How to approach any design problem**

1. Understand the problem statement and its constraints (e.g. a URL shortener for 100 million requests a month). Don't over-engineer past the stated scale. Settle the core features and draw a boundary around them.
2. Break it into near mutually exclusive components or features (Facebook: authentication, notification, feed). Pick one at a time.
3. Dissect one component. Example, feed: a web server that reads the feed from a database, plus a generator that writes into the database. Only draw a box when you know its responsibility; if unsure (the "aggregator" example), leave it out and add it later.
4. Make four technical decisions for every component:
   - Storage: database and caching.
   - Scaling and fault tolerance: multiple servers behind a load balancer, and a recovery plan if the database crashes.
   - Asynchronous processing: push a message for a consumer to do later, e.g. pre-generate the feed instead of building it when the user opens the app.
   - Communication: TCP, UDP, HTTP, WebSockets, gRPC, REST.
5. Split a component further if needed by thinking like the engineer who has to code it. The feed generator reads from the follow service, the recommendation service and the post service, merges them and stores the result in a feed database.

**Direction:** a very big problem (Facebook, Uber, Tinder) is approached top down, starting with features. A narrow, specific problem is approached bottom up, starting with the database.

**Interview line:** "I start by pinning down the requirements and scale, split the system into components, and for each one decide storage, scaling and fault tolerance, async processing and communication. I only add a box when I can state its responsibility."



## 2. Two ways to build a system

**Two ways to build any system.** Neither is a hard rule.

| Approach | How it works | Use when |
| --- | --- | --- |
| Spiral | Pick the core of the system (often the database schema, or the communication layer such as WebSockets for a messaging app) and build components around it as needed | The system is familiar and you know what it needs |
| Incremental | Start with the simplest architecture (user, load balancer, API server, database), see how each part behaves under load, find the bottleneck, re-architect, repeat | The situation is ambiguous; typical for startups |

**Choose technology from the core property and access pattern, not from habit.**

- Ask what the component needs (key-value access, expiry, ordering, strong consistency), then pick any tool that provides it.
- "I only use Redis" or "I only use DynamoDB" is rigidity. If your company is not on AWS you cannot use DynamoDB, and you still have to build the system.
- Sometimes a relational database is enough where people reach for Cassandra. Know the properties first.

**Document every option you considered and why you chose one.** If someone asks "did you think of this?", you should already have an answer. Every decision is a trade-off, so ask "can I do better here?" at every step.

**Interview line:** "I start from the access pattern and the properties I need, pick the simplest design that gives them, and note the alternatives and the trade-off I took."

## 3. The six building decisions

Every system comes down to six decisions. The pages that follow cover them.

| Decision | Where on this path |
| --- | --- |
| Database | Stages 4 and 5 |
| Caching | Stage 6 |
| Scaling | Stages 3 and 5 |
| Delegation (async work) | Stage 7 |
| Concurrency | Only the basics, in stage 4 (transactions and isolation) |
| Communication | Stages 2 and 8 |

## 4. How to tell you have built a good system

**Diagram: A starting picture**

Most designs are a subset of this. Start with the client, one server and one database, then add a box only when you have a reason.

```mermaid
flowchart LR
    U[Client] --> CDN[CDN: static files]
    U --> LB[Load balancer]
    LB --> API[Stateless API servers]
    API --> C[(Cache)]
    API --> DB[(Primary database)]
    DB -. replication .-> R[(Read replicas)]
    API --> R
    API --> Q[Queue or stream]
    Q --> W[Workers]
    W --> DB
    API --> S3[(Blob storage)]
    W --> S3
```

| Add this | When you see |
| --- | --- |
| Load balancer and more servers | One server cannot take the load, or must not be a single point of failure |
| Cache | The same data is read again and again |
| Read replicas | Reads far outnumber writes |
| Sharding | Writes or data outgrow one machine |
| Queue and workers | Work is slow and the user need not wait |
| Blob storage | Files such as images, video or exports |
| CDN | Static files and far away users |

Any system can be extended forever, so you need a test for when a design is good enough.

**The four checks**

1. **Broken into components.** "Design Facebook" is not answered by one box called Facebook.
2. **Each component has a clear, mostly exclusive responsibility.** One component's job should not overlap another's.
3. **Technical details are worked out for each component:** database and caching, scaling and fault tolerance, asynchronous processing, communication. Skip what does not apply (a web server may need nothing asynchronous).
4. **Each component is scalable, fault tolerant and available** on its own.

**Example: a feed system with separate responsibilities**

| Component | Only it does this |
| --- | --- |
| Web server | Serves the feed to users over HTTP, reading the finished feed from the database |
| Generator | Pulls candidate items from the post, follow and recommendation services into a temporary database |
| Aggregator | Filters and picks the best candidates for each user and writes the final feed |

Components may share a database. What must not overlap is the job each one does.

**Questions for check 4**

- Which database, and why? How does it cope with many more requests?
- Can the generator and aggregator work in parallel for millions of users?
- What happens if a web server, the database or an aggregator server goes down?
- Is there any part whose failure is a complete outage? Remove that **single point of failure**.

**Interview line:** "I check that the system is split into components with non-overlapping responsibilities, that storage, scaling, async work and communication are decided for each, and that each one is scalable, fault tolerant and available with no single point of failure."

## 5. Design worksheet

Copy this for your own design.

```text
Problem:
Core features (and what is out):
Scale: users, requests per second, data size, read to write ratio:

Components          Responsibility (one line each)
-

For each component:
  Storage:
  Scaling and fault tolerance:
  Async work:
  Communication:

What happens if ___ goes down?
Single points of failure:
Trade-offs I chose, and why:
```

## 6. Quick Q&A

| Question | Answer |
| --- | --- |
| First step in a design question? | Understand the problem and its constraints (scale, core features) |
| Why avoid designing for more scale than asked? | Over-engineering and losing focus |
| Four decisions per component? | Storage, scaling and fault tolerance, async processing, communication |
| Top down or bottom up? | Top down for a broad product, bottom up for a narrow problem |
| When do you skip a box on the diagram? | When you can't state its responsibility yet |
| Why pre-generate a feed asynchronously? | Building it at request time would make the app slow to load |
| How do you know a design is good? | Clear components, exclusive responsibilities, technical details decided, each scalable, fault tolerant and available |
| Why should responsibilities not overlap? | It shows each box exists for a reason and keeps the parts independent |
| Generator vs aggregator? | The generator collects candidates, the aggregator picks and builds the final feed |
| What is a single point of failure? | A component whose failure takes the whole system down |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lessons 1 to 4) and Arpit Bhayani, System Design Masterclass (session 1).
- **Updated:** 2026-12-21.
- **Added by me:** the table that maps the six decisions to the pages.

**Next: [Networking, HTTP and services](./02-networking-and-http.md)**, how does a request get there and back?

---

[Up one level](./README.md) · [Home](../README.md)
