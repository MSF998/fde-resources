# Scaling databases

Read replicas, sharding, partitioning, and how to decide which node owns a key.

**You are here:** stage 5 of 10 in the [system design path](./README.md#the-path). Before: [Databases](./04-databases.md). Next: [Caching](./06-caching.md).

```mermaid
flowchart TD
    A[Database is overloaded] --> B{Reads or writes?}
    B -- reads --> C[Cache and read replicas]
    B -- writes or size --> D[Shard]
    D --> E[Route keys: modulo or consistent hashing]
```

## 1. Scale up, replicas and sharding

**Diagram: The database is struggling**

```mermaid
flowchart TD
    A[Database is overloaded] --> B{"Can it be made bigger?"}
    B -- yes --> V["Scale up<br/>(short downtime)"]
    B -- "no, or not enough" --> C{"Mostly reads?"}
    C -- yes --> R["Read replicas<br/>or a cache"]
    C -- "no, writes or size" --> S["Shard. Choose a key that<br/>avoids cross-shard queries"]
```

**Diagram: Replication: synchronous vs asynchronous**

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

**Vertical scaling**

- Add CPU, RAM and disk to the database. Cloud providers make it a couple of clicks.
- It needs a short **downtime**, because the database reboots.
- It has a hardware limit. Still, it is simple, so use it before taking on horizontal scaling.

**Read replicas (scale reads)**

- Most workloads are read heavy, for example 90 reads to 10 writes.
- The **master** takes writes. **Replicas** (followers) copy it and serve reads.
- Routing is not automatic. The API server holds one connection object per database and picks one for each query.

**Replication**

| Mode | How it works | Gain | Cost |
| --- | --- | --- | --- |
| Synchronous | Reply only after the write is on master and replica | Strong consistency, almost no lag | Slower writes |
| Asynchronous (most common) | Reply after the master writes. The replica periodically pulls new changes and applies them | Fast writes | **Replica lag:** a read may miss a recent write |

**Sharding (scale writes)**

- Use it when writes outgrow the biggest single machine.
- Split the data into mutually exclusive subsets, one per node. For example keys A to J, K to T and U to Z, so each of three shards carries only part of the keys.
- **Routing logic** in the API server picks the shard for each key.

**Interview line:** "I scale up first. Then I add read replicas for read load, usually with asynchronous replication and some lag, and shard when writes outgrow one machine."

## 2. Sharding and partitioning

**Diagram: Sharding and partitioning**

```mermaid
flowchart LR
    API["API server<br/>routing logic"] -->|keys A to J| S1[(Shard 1)]
    API -->|keys K to T| S2[(Shard 2)]
    API -->|keys U to Z| S3[(Shard 3)]
```

People use the two words loosely. In short, a **database is sharded** and **data is partitioned**.

- **Partitioning:** splitting data into mutually exclusive subsets.
- **Sharding:** spreading across multiple database servers. Each server is a **shard**.

**Why:** if one database handles 1,000 writes per second at its largest size and you need 1,500, two shards with half the data each take about 750 each, with room up to 2,000.

**Partitions and shards are separate choices.** 100 GB split into partitions of 30, 10, 30, 20 and 10 GB can sit on two shards in any arrangement, as long as the API server can route to the right one. If a shard gets hot, move a partition to another.

**Ways to partition**

| Type | Split by | Example |
| --- | --- | --- |
| Horizontal (most common) | Rows of the same table | Some users in one database, the rest in another |
| Vertical | Tables | Auth tables in one database, profile tables in another, as when moving a monolith to microservices |

**The four combinations**

|  | Not partitioned | Partitioned |
| --- | --- | --- |
| **Not sharded** | One database with everything (monolith) | Separate `authentication` and `profile` databases on one MySQL server |
| **Sharded** | Read replicas: the same data on several servers | Each partition on its own server, as with classic microservices |

**Trade-offs of sharding**

- Gains: more reads and writes, more storage, and partial availability if one shard fails.
- Costs: operational complexity, routing logic and expensive **cross-shard queries**. Transactions across shards need distributed transactions and lose simple consistency.

**Design rule:** choose the sharding key so that cross-shard queries are rare or never happen.

**Interview line:** "Partitioning splits the data and sharding places it on separate servers. I pick the partition key to avoid cross-shard queries, because they are slow and need distributed transactions."

## 3. Running replicas and shards in practice

The database is the most critical and most brittle part, so protect it. Three levers:

| Lever | How | Notes |
| --- | --- | --- |
| Vertical | Change the machine type | Easy, has a limit |
| **Read replicas** | One master takes writes, replicas copy it asynchronously. Reads go to replicas | Works because most apps are 90:10 or 99:1 reads to writes |
| **Sharding** | Split data into mutually exclusive subsets across masters (for example by hash of user id). Each can have its own replicas | Needed when write load or data volume outgrows one node |

```mermaid
flowchart LR
    API[API server] -->|writes and critical reads| M[Master]
    API -->|ordinary reads| R1[Replica 1]
    API -->|ordinary reads| R2[Replica 2]
    M -.->|replicas pull changes| R1
    M -.->|replicas pull changes| R2
```

Details:
- **Replication is pull based.** Replicas ask the master for changes. The master does not push.
- **Routing is your job** in the simplest setup. The API server opens one connection per database and picks it per use case. Profile reads can go to a replica. A bank balance read goes to the master, because replication lag could show a wrong value.
- **Sharding by hash** works the same way: the API server hashes the user id, picks the shard, uses that connection. Proxy layers exist, but learn the naive way first because not every database has one.
- **Vertical sharding** is a different split: put some tables in one database and some in another.
- Each database gets its own **connection pool**, since TCP connections are stateful and per pair of servers. The pool can live in the API server or a proxy.
- **Master failure:** leader election promotes a replica. On a managed service (AWS) the cloud does it. If you run it yourself, you must build it. 
- **How many replicas?** Each replica reads from the master and costs master CPU, memory and network. About 5 is fine. For more, chain them: replicas of replicas. If the master still struggles, shard.
- **Multi-master** is possible but means conflict handling, which is use case specific. Order of preference: read replicas, then sharding, then multi-master.
- A "cluster" from a vendor is usually sharding under one endpoint, so you do not route yourself. Open source databases without it need you to implement sharding.
- If a read heavy API cannot cache everything, the only answer is more replicas plus more API servers.

**Interview line:** "Reads are the usual bottleneck, so I add replicas and route non-critical reads to them. I shard when the master's write load or data size is too much, and I always scale bottom up so the database is ready before the API tier."

## 4. Consistent hashing

**Diagram: Consistent hashing**

A key belongs to the first node clockwise. The ring here runs from 0 to 15.

```mermaid
flowchart LR
    N0["Node 0 at 3<br/>owns 13 to 3"] --> N2["Node 2 at 8<br/>owns 4 to 8"]
    N2 --> N1["Node 1 at 12<br/>owns 9 to 12"]
    N1 --> N0
```

Adding a node takes keys only from the next node clockwise. Removing one hands its keys to that next node.

**What it is (and isn't)**

- Consistent hashing is an algorithm, really a function call, that answers one question: which node owns this key (or request, or partition)? It is not a service, and it does not move data for you.

**Hash-based routing and why it breaks for stateful nodes**

- A load balancer or proxy computes `hash(key) mod N` to pick one of N nodes. For stateless API servers this is fine: removing a server just changes N, and any server can handle any request.
- For a distributed key-value store the nodes are stateful: a key must always go to the node holding it. If N changes (say 3 to 2), the hash of most keys maps to a different node, so you must re-hash every key and move data before serving. In the source's example 3 of 6 keys (about 50 percent) had to move; with billions of keys that is a huge transfer.

**How consistent hashing works**

- Use the same hash function without the modulo; its output range (e.g. 0 to 2^128 - 1, or 0 to 15 in the example) forms a ring.
- Each node is placed on the ring at the hash of its identifier (IP): node 0 at slot 3, node 2 at 8, node 1 at 12.
- To find the owner of a key, hash the key to a point on the ring and take the first node clockwise (the next node to the right, wrapping around). Key hashing to 0 belongs to node 0 (slot 3); key hashing to 10 belongs to node 1 (slot 12).
- Implementation: not a linked list. Keep a sorted array of node positions and use a binary search to find the next node. It lives inside the proxy or load balancer as a function.

**Scaling up and down**

- Add a node: hash its identifier to a slot (say slot 1). Only the keys between the previous node and the new slot, which used to belong to the next node clockwise, now belong to the new node. Operationally: snapshot that next node, build the new node from the snapshot, add it to the ring, then delete the keys the old node no longer owns. No other node is touched.
- Remove a node: copy everything it holds to the next node clockwise, then remove it from the ring. Only that neighbor is affected.
- Result: minimal data movement compared with `mod N`.
- Not covered in the source: with few nodes the ring can be unbalanced, and production systems usually place each node at many points on the ring (virtual nodes) to even out load.

**Interview line:** "Consistent hashing places nodes and keys on a hash ring; a key belongs to the next node clockwise. When a node is added or removed only its neighbor's keys move, instead of most keys as with hash mod N. It only tells you who owns a key; I still handle the data movement."

## 5. Quick Q&A

| Question | Answer |
| --- | --- |
| Downside of vertical scaling? | Downtime during the upgrade and a hard limit |
| What do read replicas scale? | Reads, not writes |
| Who decides where a query goes? | The API server |
| Synchronous vs asynchronous replication? | Consistency with slower writes, or fast writes with lag |
| What is replica lag? | The delay before a write on the master appears on the replica |
| How do you scale writes? | Sharding |
| Sharding vs partitioning? | Sharding is about multiple servers, partitioning about splitting data |
| Horizontal vs vertical partitioning? | By rows, or by tables |
| Can you partition without sharding? | Yes, several databases on one server |
| Can you have several servers without partitioning? | Yes, read replicas |
| Main cost of sharding? | Complexity and cross-shard queries |
| How do you handle a hot shard? | Move a partition to another shard |
| Does adding read replicas hurt the master? | A little. Keep to about 5, or chain replicas, or shard |
| Is replication push or pull? | Pull, replicas fetch from the master |
| Formula to choose sharding or replicas? | No. Look at data, constraints and access pattern |
| What problem does consistent hashing solve? | Data ownership with minimal data movement when nodes change |
| Why does hash mod N fail for stateful nodes? | Changing N remaps most keys, forcing large data transfers |
| Does it work for stateless servers? | Yes, `mod N` is fine there since any server can serve any request |
| Who owns a key on the ring? | The first node clockwise from the key's hash |
| What happens when a node is added? | Only the next node's keys that now fall before the new node move |
| What happens when a node is removed? | Its data goes to the next node clockwise |
| Is it a service? | No, it is a function call in the proxy or load balancer |
| How is it implemented? | A sorted array of node positions plus binary search |

## 6. Practice

- Set up two databases with one replicating the other, and route reads and writes from a small API server.
- Read Arpit Bhayani's 2020 blog post on consistent hashing and implement it in your language with a sorted array and binary search.

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lessons 7, 8, 24) and Arpit Bhayani, System Design Masterclass (session 2).
- **Updated:** 2026-12-21.
- **Not verified:** the figure of about 5 replicas per primary is a rule of thumb from the session, not a database limit.

**Next: [Caching](./06-caching.md)**, how do I avoid doing the same work twice?

---

[Up one level](./README.md) · [Home](../README.md)
