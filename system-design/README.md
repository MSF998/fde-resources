# System Design

One path from first principles to worked designs, merged from three courses by topic. Every page ends with a **Next** link.

**Start here: [How to approach system design](./01-how-to-approach.md)**

## The path

```mermaid
flowchart TD
    subgraph Core
        A[1 Approach] --> B[2 Networking] --> C[3 Scaling servers] --> D[4 Databases] --> E[5 Scaling databases]
        E --> F[6 Caching] --> G[7 Queues and streams] --> H[8 Live updates] --> I[9 Resilience] --> J[10 Storage and data]
    end
    B --> AU[Auth and OAuth branch]
    J --> K[12 case studies]
    K --> L[9 design documents]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1 | What do I do with a design question? | [How to approach system design](./01-how-to-approach.md) | Run the steps on any product and say when the design is good enough |
| 2 | How does a request get there and back? | [Networking, HTTP and services](./02-networking-and-http.md) | Trace a request from typing a name to the response |
| 3 | One server is not enough. What now? | [Scaling servers and load balancing](./03-scaling-and-load-balancing.md) | Scale the API tier without a single point of failure |
| 4 | Where does the data live, and what does it promise? | [Databases](./04-databases.md) | Choose a database and defend it |
| 5 | What when the database is the bottleneck? | [Scaling databases](./05-scaling-databases.md) | Choose between replicas, sharding and consistent hashing |
| 6 | How do I avoid doing the same work twice? | [Caching](./06-caching.md) | Place a cache and say what staleness it costs |
| 7 | What need not happen inside the request? | [Queues, streams and background work](./07-queues-and-streams.md) | Pick a queue, a stream or pub/sub |
| 8 | How does the client hear about changes? | [Live updates: polling, SSE and WebSockets](./08-live-updates.md) | Pick the lightest pattern that works |
| 9 | What happens when something breaks? | [Availability and resilience](./09-availability-and-resilience.md) | Stop one failure from becoming an outage |
| 10 | What about files, huge sets and huge jobs? | [Blob storage, Bloom filters and big data](./10-storage-and-data-structures.md) | Name the right tool for each |
| Auth | How do users and services prove who they are and what they may do? | [Authentication and OAuth](./auth/) | Explain OAuth with PKCE, OIDC and token validation, and design auth for a SaaS and for an AI agent |
| Cases | Can I put it together? | [Case studies](./case-studies/) | Design one unseen product in 40 minutes |
| Documents | What do I write before building? | [Design documents](./design-docs/) | Take an idea from BRD to LLD |

Revising: [interview Q&A](./interview-qa.md). Designing with a model in the loop: [AI system design](../ai-engineering/ai-system-design.md). Both together on AWS, with a repo layout: [distributed AI system on AWS](../ai-engineering/production/distributed-ai-system-on-aws.md).

---

[Home](../README.md)
