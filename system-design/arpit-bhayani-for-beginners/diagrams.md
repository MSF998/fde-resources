# System design in pictures

Diagrams and flows for [the notes](./notes.md), to learn from and to reuse in your own designs. Numbers in headings are the matching note sections.

- [Apply it: designing your own system](#apply-it-designing-your-own-system)
- [Decision charts](#decision-charts)
- [Building blocks](#building-blocks)
- [Case studies](#case-studies)
- [Blank worksheet](#blank-worksheet)

**How to learn with this:** pick a diagram, cover it, redraw it from memory, then say why each box is there. If you cannot say what a box is responsible for, remove it.

## Apply it: designing your own system

### The process ([1](./notes.md#1-what-system-design-is-and-how-to-approach-it), [2](./notes.md#2-how-to-tell-you-have-built-a-good-system))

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

### A starting picture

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

## Decision charts

### Which database? ([7](./notes.md#7-non-relational-databases), [8](./notes.md#8-picking-the-right-database-and-what-caching-is))

```mermaid
flowchart TD
    A{"Need sophisticated<br/>graph algorithms?"} -- yes --> G[Graph database]
    A -- no --> B{"Fits on one node?"}
    B -- yes --> C{"Key lookups only,<br/>and very fast?"}
    C -- yes --> RD[Redis]
    C -- no --> REL["Relational<br/>(correctness, complex queries)"]
    B -- no --> D{"Access only by key?"}
    D -- yes --> KV[Key-value store]
    D -- no --> E{"Need joins and<br/>know SQL well?"}
    E -- yes --> SH[Relational, sharded by hand]
    E -- no --> DOC[Document database]
```

### The database is struggling ([5](./notes.md#5-scaling-databases-vertical-read-replicas-and-sharding), [6](./notes.md#6-sharding-and-partitioning))

```mermaid
flowchart TD
    A[Database is overloaded] --> B{"Can it be made bigger?"}
    B -- yes --> V["Scale up<br/>(short downtime)"]
    B -- "no, or not enough" --> C{"Mostly reads?"}
    C -- yes --> R["Read replicas<br/>or a cache"]
    C -- "no, writes or size" --> S["Shard. Choose a key that<br/>avoids cross-shard queries"]
```

### How should two parts talk? ([10](./notes.md#10-asynchronous-processing-message-queues-and-kafka), [11](./notes.md#11-real-time-pubsub-and-load-balancers), [13](./notes.md#13-leader-election-client-server-model-http-and-websockets))

```mermaid
flowchart TD
    A{"Does the caller need<br/>the answer now?"} -- yes --> B{"Must the server push<br/>updates later?"}
    B -- yes --> WS[WebSocket]
    B -- no --> H[HTTP request]
    A -- no --> C{"Who should get<br/>the message?"}
    C -- "one of many identical workers" --> Q[Message queue]
    C -- "every interested service" --> K["Stream, such as Kafka"]
    C -- "whoever is listening now,<br/>loss is fine" --> P[Pub/sub]
```

## Building blocks

### Cache-aside read ([8](./notes.md#8-picking-the-right-database-and-what-caching-is), [9](./notes.md#9-populating-and-scaling-a-cache-and-caching-at-different-levels))

```mermaid
sequenceDiagram
    participant A as API server
    participant C as Cache
    participant D as Database
    A->>C: get key
    alt hit
        C-->>A: value
    else miss
        C-->>A: nothing
        A->>D: query
        D-->>A: rows
        A->>C: set key with expiry
    end
```

Where to cache, nearest the user first: client, CDN, remote cache, database. Every extra layer is one more thing to invalidate.

### Transactions and isolation ([3](./notes.md#3-relational-databases-and-acid), [4](./notes.md#4-database-isolation-levels))

Under **repeatable read**, T2 keeps seeing the old value even after T1 commits.

```mermaid
sequenceDiagram
    participant T1
    participant DB
    participant T2
    T2->>DB: read row
    DB-->>T2: a
    T1->>DB: update row to b
    T1->>DB: commit
    T2->>DB: read row again
    DB-->>T2: still a
```

| Level | Second read in T2 |
| --- | --- |
| Read uncommitted | `b`, even before the commit |
| Read committed | `b`, after the commit |
| Repeatable read | `a` |
| Serializable | T1's update and T2's read block each other until one finishes |

### Replication: synchronous vs asynchronous ([5](./notes.md#5-scaling-databases-vertical-read-replicas-and-sharding))

```mermaid
sequenceDiagram
    participant A as API server
    participant M as Master
    participant R as Replica
    Note over A,R: Synchronous: slower, no lag
    A->>M: write
    M->>R: write
    R-->>M: done
    M-->>A: done
    Note over A,R: Asynchronous: fast, replica can lag
    A->>M: write
    M-->>A: done
    R->>M: what is new?
    M-->>R: changes
```

### Sharding and partitioning ([6](./notes.md#6-sharding-and-partitioning))

```mermaid
flowchart LR
    API["API server<br/>routing logic"] -->|keys A to J| S1[(Shard 1)]
    API -->|keys K to T| S2[(Shard 2)]
    API -->|keys U to Z| S3[(Shard 3)]
```

### Queue vs stream ([10](./notes.md#10-asynchronous-processing-message-queues-and-kafka))

```mermaid
flowchart LR
    subgraph Queue: each message goes to one worker
        P1[Producer] --> Q[[Queue]]
        Q --> W1[Worker 1]
        Q --> W2[Worker 2]
    end
    subgraph Stream: every group reads every message
        P2[Producer] --> T[[Topic with partitions]]
        T --> G1[Search indexer group]
        T --> G2[Counter group]
    end
```

### Load balancing ([11](./notes.md#11-real-time-pubsub-and-load-balancers))

```mermaid
flowchart LR
    C[Clients] --> LB{Load balancer}
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    LB -. unhealthy, skipped .-> S3[Server 3]
```

Servers alike: round robin. Unequal: weighted. Uneven request times: least connections. Need stickiness: hash.

### Circuit breaker ([12](./notes.md#12-circuit-breakers-and-data-redundancy))

```mermaid
flowchart TD
    A[Feed service] --> F{"Flag: is profile<br/>service healthy?"}
    F -- yes --> P[Call profile service]
    F -- no --> D[Return a default, or leave it out]
    Ops[Operator or health check] -->|sets flag| Store[(Flag store)]
    Store -. push by pub/sub to cached flags .-> F
```

### Leader election ([13](./notes.md#13-leader-election-client-server-model-http-and-websockets))

```mermaid
flowchart TD
    L[Orchestrator leader] -->|watches and replaces| W1[Worker 1]
    L --> W2[Worker 2]
    W1 -->|watch and replace| S[Backend servers]
    W2 --> S
    W1 -. if the leader dies, workers elect a new one .-> L
```

### Blob storage and CDN ([9](./notes.md#9-populating-and-scaling-a-cache-and-caching-at-different-levels), [14](./notes.md#14-blob-storage-and-s3))

```mermaid
flowchart LR
    U[User] -->|upload| API[API server]
    API --> S3[(Blob storage)]
    API --> DB[(Database: object key only)]
    U -->|download static file| CDN[CDN edge]
    CDN -->|on a miss| S3
```

### Bloom filter ([15](./notes.md#15-bloom-filters))

```mermaid
flowchart TD
    A[Is this item in the set?] --> B{"Bits for its hashes<br/>all set?"}
    B -- no --> N[Definitely not. Trust it]
    B -- yes --> M["Maybe. Check the source of truth<br/>if a wrong yes matters"]
```

### Consistent hashing ([16](./notes.md#16-consistent-hashing))

A key belongs to the first node clockwise. The ring here runs from 0 to 15.

```mermaid
flowchart LR
    N0["Node 0 at 3<br/>owns 13 to 3"] --> N2["Node 2 at 8<br/>owns 4 to 8"]
    N2 --> N1["Node 1 at 12<br/>owns 9 to 12"]
    N1 --> N0
```

Adding a node takes keys only from the next node clockwise. Removing one hands its keys to that next node.

### Big data job ([17](./notes.md#17-introduction-to-big-data-tools))

```mermaid
flowchart LR
    J[Job] --> M[Coordinator]
    M --> W1[Worker: part 1]
    M --> W2[Worker: part 2]
    M --> W3[Worker: part 3]
    W1 --> R[Merged result]
    W2 --> R
    W3 --> R
```

## Case studies

Each one ends with the idea worth reusing.

### E-commerce product listing ([18](./notes.md#18-case-study-e-commerce-product-listing-page))

```mermaid
flowchart LR
    Cu[Customer site] --> LB[Load balancer]
    Ad[Admin site] --> LB
    LB --> API[Catalog backend]
    API -->|writes and reads| P[(Primary)]
    API -->|reads| R[(Replicas)]
    P -. replication .-> R
```

**Reuse:** size the data first. Replicas need no invalidation, a cache does.

### API rate limiter ([19](./notes.md#19-case-study-api-rate-limiter))

```mermaid
flowchart LR
    C[Client] --> G["Gateway or middleware<br/>with limiter library"]
    G -->|count per user, with expiry| R[(Sharded Redis)]
    G -->|under limit| S[Service]
    G -->|over limit| X[429]
```

**Reuse:** a library avoids the network hops of another service.

### Notification service ([20](./notes.md#20-case-study-notification-service))

```mermaid
flowchart LR
    T[Teams] --> CS[Control service]
    CS --> Meta[(Templates)]
    CS -->|single| PQ[[Priority queues P1 P2 P3]]
    CS -->|bulk| BQ[[Bulk queue]]
    BQ --> It[Iterator servers]
    It --> UR[(Users replica)]
    It -->|already sent?| BF[(Bloom filter)]
    It --> PQ
    PQ --> W[Workers]
    W --> Pr[Email, push and SMS providers]
    W --> BF
```

**Reuse:** separate priorities so bulk work cannot starve urgent work.

### Real-time abuse masker ([21](./notes.md#21-case-study-real-time-abuse-masker))

```mermaid
flowchart LR
    V[Viewers] <-->|WebSocket| S["Stream server<br/>trie in memory"]
    A[Admin UI] --> F[(Word list in S3)]
    F -->|loaded at boot| S
```

**Reuse:** not everything needs to be a service.

### Tinder-style feed ([22](./notes.md#22-case-study-tinder-style-feed))

```mermaid
flowchart LR
    App[App] --> API[API]
    App -->|location| Geo[(Redis geo)]
    API --> Q[[Queue]]
    Q --> Gen[Feed generator]
    Gen --> Geo
    Gen --> Prof[(Profiles)]
    Gen --> BF[(Bloom filter per user)]
    Gen --> Feed[(Feed table)]
    API --> Feed
    API -->|both said yes| M[(Matches)]
```

**Reuse:** one record per feed item, never one ever-growing list.

### Twitter trends ([23](./notes.md#23-case-study-twitter-trends-page))

```mermaid
flowchart LR
    Tw[Tweets] --> K[[Kafka]]
    K --> N[Fetch news links and cluster]
    N --> ES[(Elasticsearch clusters)]
    K --> Cl[Clean and tag entities]
    Cl --> Ct[(Counts per time window)]
    Ct --> Rank[Score and rank]
    Rank --> Job[Periodic enrich job]
    ES --> Job
    Job --> Tr[(Trends table)]
    API[Trends API] --> Tr
```

**Reuse:** do the heavy work in the background and serve a precomputed table.

### URL shortener ([24](./notes.md#24-case-study-url-shortener))

```mermaid
flowchart TD
    subgraph Create
        A[API server] -->|random server and range| T[(Ticket servers)]
        A -->|base-62 code| KV[(Code to URL store)]
    end
    subgraph Redirect
        U[Browser] --> B[API server]
        B --> C[(Redis)]
        B -->|on miss| KV
        B --> K[[Kafka]]
        K --> An[(Analytics store)]
        B -->|301| U
    end
```

**Reuse:** hand out ranges so many nodes can create unique ids.

### Pastebin / Gists ([25](./notes.md#25-case-study-pastebin--github-gists))

```mermaid
flowchart LR
    U[User] --> API[API server]
    API --> S3[(S3: file)]
    API --> DB[(Metadata)]
    Cron[Daily cleanup] --> DB
    Cron --> S3
    API --> K[[Kafka]] --> ES[(Analytics)]
```

**Reuse:** derive the file path instead of storing it, and skip a cache when reads are rare.

### Fraud detection ([26](./notes.md#26-case-study-fraud-detection-system))

```mermaid
flowchart TD
    subgraph Online: within 200 ms
        T[Transaction API] --> F["Fraud service<br/>model in memory"]
        T --> DB[(Transactions)]
        F -->|fraud| Sup[Customer support]
    end
    subgraph Offline
        Sup --> SDB[(Support database)]
        SDB --> Spark[Spark: join and clean]
        DB --> Spark
        Spark --> S3[(S3 data)]
        S3 --> Train[Spark MLlib training]
        Train --> Model[(Model in S3)]
    end
    Model -->|loaded at boot| F
```

**Reuse:** train offline, serve from memory online.

### Recommendation engine ([27](./notes.md#27-case-study-recommendation-engine))

```mermaid
flowchart LR
    Src[(Orders, products, users)] --> Sp[Spark jobs]
    Sp --> S3[(S3)]
    S3 --> ML[Cluster items and users]
    ML --> G[(Graph database)]
    ML --> Gen[Generator]
    G --> Gen
    Gen --> Rec[(Per user list)]
    API[Recommendation API] --> Rec
    API -->|list used up| Gen
```

**Reuse:** precompute what is too slow to compute on request.

### Web crawler ([28](./notes.md#28-case-study-web-crawler))

```mermaid
flowchart LR
    Sch[Scheduler and re-index requests] -->|hash domain onto ring| Q[[Queue per crawler group]]
    Q --> C[Crawlers]
    C --> UDB[(URL and domain database)]
    C --> D[Local disk]
    D --> Z[Zip and upload daemon]
    Z --> S3[(S3 batches)]
    S3 --> Sp[Spark parse]
    Sp --> Idx[(Inverted index)]
```

**Reuse:** work backwards from the output, and batch small writes.

## Blank worksheet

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

```mermaid
flowchart LR
    Client --> Server --> Database[(Database)]
```
