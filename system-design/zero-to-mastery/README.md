# System design: Zero To Mastery, part 1

Notes from lessons 1 to 32 of the *Master the Coding Interview: System Design + Architecture* course, for building and interviews. Everything is in [part-1-notes.md](./part-1-notes.md), and the links below jump to each topic.

## The big picture

```mermaid
flowchart LR
    Client[Browser or app] --> DNS
    Client --> CDN
    Client --> LB[Load balancer]
    LB --> Web[Web servers]
    Web --> Cache
    Web --> DB[(Database)]
    Web --> Queue[Job queue]
    Queue --> Jobs[Job servers]
    Jobs --> DB
    Web --> Services
    Web --> Hose[Data hose] --> Warehouse[(Data warehouse)]
    DB --> Backup[(Cloud storage)]
```

## Find a topic

### [How a request travels](./part-1-notes.md#how-a-request-travels)

| Topic | What it covers |
| --- | --- |
| [Why system design is hard to fake](./part-1-notes.md#why-system-design-is-hard-to-fake) | What interviewers look for |
| [Browser, client and server](./part-1-notes.md#browser-client-and-server) | Requests and responses |
| [DNS](./part-1-notes.md#dns) | Names to IP addresses, IPv4 and IPv6 |
| [Web server](./part-1-notes.md#web-server) | What it does and the resources it uses |
| [Vertical vs horizontal scaling](./part-1-notes.md#vertical-vs-horizontal-scaling) | Bigger server or more servers |
| [Load balancer](./part-1-notes.md#load-balancer) | Spreading traffic, latency |
| [Session persistence](./part-1-notes.md#session-persistence-sticky-sessions) | Sticky sessions |

### [Databases, caching, jobs and queues](./part-1-notes.md#databases-caching-jobs-and-queues)

| Topic | What it covers |
| --- | --- |
| [Web server and database](./part-1-notes.md#web-server-and-database) | Business and application logic |
| [Caching](./part-1-notes.md#caching) | Cache hits, misses and TTL |
| [Jobs and job servers](./part-1-notes.md#jobs-and-job-servers) | Background work |
| [Queues and priority queues](./part-1-notes.md#queues-and-priority-queues) | FIFO and priorities |

### [Services, data, cloud storage and CDN](./part-1-notes.md#services-data-cloud-storage-and-cdn)

| Topic | What it covers |
| --- | --- |
| [Services](./part-1-notes.md#services) | Microservices by domain |
| [Access token flow](./part-1-notes.md#access-token-flow-between-services) | Authentication between services |
| [Data hose and data warehouse](./part-1-notes.md#data-hose-and-data-warehouse) | Collecting user events |
| [Cloud storage](./part-1-notes.md#cloud-storage) | Backups and blob storage |
| [CDN](./part-1-notes.md#cdn-content-delivery-network) | Edge servers |

### [Availability and reliability](./part-1-notes.md#availability-and-reliability)

| Topic | What it covers |
| --- | --- |
| [Goal of system design](./part-1-notes.md#goal-of-system-design) | Architecture, interfaces and data |
| [Availability](./part-1-notes.md#availability) | The formula and the nines |
| [Reliability](./part-1-notes.md#reliability) | MTBF and fault tolerance |

### [Networking](./part-1-notes.md#networking-osi-tcpip-tcp-udp-proxies)

| Topic | What it covers |
| --- | --- |
| [OSI model](./part-1-notes.md#osi-model-7-layers-any-two-systems) | The seven layers |
| [TCP/IP model](./part-1-notes.md#tcpip-model-4-layers-the-internet) | The four layers |
| [TCP](./part-1-notes.md#tcp-connection-oriented-guaranteed-delivery) | Three way handshake, guaranteed delivery |
| [UDP](./part-1-notes.md#udp-connectionless-fast-no-guarantees) | Speed over delivery, comparison with TCP |
| [Proxies](./part-1-notes.md#proxies) | Forward and reverse |

### [Load balancing, clustering, CAP, ACID and BASE](./part-1-notes.md#load-balancing-strategies-clustering-cap-acid-and-base)

| Topic | What it covers |
| --- | --- |
| [Load balancing strategies](./part-1-notes.md#load-balancing-strategies) | Round robin, weighted, least connections |
| [Single point of failure](./part-1-notes.md#single-point-of-failure) | Redundant backups |
| [Clustering](./part-1-notes.md#clustering) | How it differs from load balancing |
| [Databases in system design](./part-1-notes.md#databases-in-system-design) | Choosing and protecting a database |
| [CAP theorem](./part-1-notes.md#cap-theorem) | Consistency or availability |
| [ACID](./part-1-notes.md#acid-relational--sql-databases) | Relational guarantees |
| [BASE](./part-1-notes.md#base-nosql-databases) | NoSQL, and when to choose which |

## Revising

- [Interview Q&A](./part-1-notes.md#interview-qa): 20 questions with short answers.
- Each of the six sections above ends with an **interview line** to say out loud.
- [Notes and caveats](./part-1-notes.md#notes): what is not covered or not verified.

## Related

- [Arpit Bhayani, System Design for Beginners](../arpit-bhayani-for-beginners/notes.md): building blocks and case studies
- [Databases and basics](../databases-and-basics/)
- [Design document guides](../design-docs/)
