# Scaling servers and load balancing

Bigger machines or more machines, and the load balancer that makes more machines work.

**You are here:** stage 3 of 10 in the [system design path](./README.md#the-path). Before: [Networking, HTTP and services](./02-networking-and-http.md). Next: [Databases](./04-databases.md).

```mermaid
flowchart TD
    A[One server is too busy] --> B{Can it be made bigger?}
    B -- yes, and it is enough --> V[Scale up]
    B -- no --> H[Scale out behind a load balancer]
    H --> C[Scale the database and dependencies first]
```

## 1. Vertical and horizontal

|  | Vertical | Horizontal |
| --- | --- | --- |
| What | Add resources to one server (more disk, RAM, CPU, network) | Clone the server many times |
| Database | Same one | Clones share one database (data is not duplicated), only the application logic is cloned |
| Catch | Ceiling of one machine, single point of failure | Needs something to spread the traffic: a load balancer |

- You can keep resizing a machine (16 GB to 32 to 1 TB), but not forever.
- The limit is **hardware**, not the cloud console. Components connect over buses that must match in protocol and capacity, like a phone that takes a 256 GB SD card but will not recognise 512 GB. Going higher needs different hardware, and a data centre may not have it.
- Good practice: start vertical (simple), move to horizontal later. Do not optimise early.

**Horizontal scaling**

- Add machines. Gives **linear amplification**: if one machine handles 100 requests per second, 500 needs 5 machines.
- You only know the per machine number by **load testing**. There is no formula. Do not guess a figure for an instance type.
- **Autoscaling** adds instances when a rule trips (for example average CPU above 60%, add one). It only starts and registers machines behind the load balancer. You write the rules.
- It reacts too slowly for sudden spikes (a marketing push notification). For big campaigns, scale up beforehand, in coordination with marketing.

## 2. Scale bottom up

Adding API servers just pushes more load to the database, caches and other services, which may fall over. Failures then cascade, and this is a leading cause of major outages.

```mermaid
flowchart BT
    DB[1. Database and central cache] --> S[2. Dependent services]
    S --> API[3. API servers]
    API --> U[4. Open to users]
```

For a campaign this is a team or org level effort. Dependent teams must scale first or share their own scaling rules.

## 3. Load balancers

**Diagram: Load balancing**

```mermaid
flowchart LR
    C[Clients] --> LB{Load balancer}
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    LB -. unhealthy, skipped .-> S3[Server 3]
```

Servers alike: round robin. Unequal: weighted. Uneven request times: least connections. Need stickiness: hash.

**Load balancers**

- A load balancer (LB) is the single point of contact for a group of backend servers. It has a static IP or DNS name (e.g. `auth.example.com`), so clients don't need to know individual server addresses. It picks a backend using an algorithm, forwards the request, and passes the response back.
- The caller can be a human or another service: auth service calls the profile service through the profile service's load balancer.
- Advantages: scalability (add or remove servers behind it with no client changes; 200 req/min with one 100 req/min server, add a second; add a third for a sale) and availability (it stops sending traffic to an unhealthy server, so one crash is not an outage).

| Algorithm | How it picks | Use when |
| --- | --- | --- |
| Round robin | Next server in order, wrapping around | Default; servers are uniform |
| Weighted round robin | Round robin in proportion to weights (e.g. 1:2:1 for 4 GB, 8 GB, 4 GB servers) | Servers have unequal capacity |
| Least connections | Server with the fewest open connections from the LB | Requests vary a lot in duration (1 second to 5 minutes) |
| Hash based | Hash of a parameter (IP, user id, URL) modulo the number of servers | You need stickiness: all requests of a user go to the same server |

- Hash-based routing gives near-uniform spread yet stays sticky per key. Note that changing the number of servers changes the modulo and remaps keys; consistent hashing (stage 5) addresses this.

Weighted round robin also lets you send a small share of traffic to a server with a new build.

**Interview line:** "A load balancer gives clients one stable address, spreads traffic (round robin, weighted, least connections or hash), and stops sending to unhealthy servers."

## 4. Sticky sessions

- Chat or a scrolling feed needs the same server to keep serving a client, because that server knows the session state.
- The load balancer remembers which client is locked to which server and forwards every request there, even if that server already has more traffic.
- If that server dies, another takes over, but it must catch up on the session. Session state can be kept on the client (sent with each request) or at the load balancer. The user sees a delay. Goal: minimise how often this happens, not eliminate it.

**Interview line:** "DNS turns the name into an IP, the load balancer is the single entry point that spreads traffic and drops dead servers, the web servers run the same application logic against a shared database, and where I need sessions I make them sticky or store the state outside the server."

Prefer keeping session state outside the server (in a token or a shared store), so any server can take any request.

## 5. Single points of failure and clusters

- A single load balancer is a single point of failure: if it crashes the whole system is down.
- Fix: a redundant backup load balancer (passive until the primary fails). It costs more and adds complexity, but you almost always want it unless traffic is very low. Hunt for single points of failure and add backups.

**Clustering**

- Clustering is used together with load balancing, not instead of it. Zoom into one "server" in the diagram: it is really a cluster of nodes that act as one entity with one shared IP address.
- One node is the leader. Requests go to it and it spreads them to the other nodes.
- Unlike load balanced servers, cluster nodes **know about each other and keep syncing state**, so if one dies another picks up its work with little delay. All nodes are identical.
- Active and passive nodes: some nodes take traffic, passive ones stay in sync and take over on failure. Saves cost compared with running everything active.

|  | Load balancing | Clustering |
| --- | --- | --- |
| Servers aware of each other | No | Yes, constantly syncing state |
| Where | In front of the servers | Inside one logical server |
| Goal | Spread requests | Work as one unit with fast failover |

**Interview line:** "The load balancer and the database are single points of failure until I add a standby. Load balanced servers do not know about each other, cluster nodes do and sync state."

## 6. Quick Q&A

| Question | Answer |
| --- | --- |
| Vertical vs horizontal scaling? | Vertical adds resources to one server (ceiling, single point of failure). Horizontal clones servers behind a load balancer and shares one database. |
| How do you handle sessions with multiple servers? | Sticky sessions at the load balancer, or keep session state on the client or in a shared store so any server can take over (with some catch up delay). |
| Load balancing vs clustering? | Load balanced servers are unaware of each other. Cluster nodes act as one unit, know each other and sync state for fast failover. |
| What is a single point of failure and how do you fix it? | One component whose failure takes the system down (load balancer, database). Add redundant, passive backups. |
| What does a load balancer abstract? | The number and addresses of the backend servers |
| When use weighted round robin? | When servers have different capacity |
| When use least connections? | When request durations vary widely |
| How do you get sticky sessions? | Hash-based routing on user id or IP |
| Two main LB benefits? | Horizontal scalability and availability |
| Does autoscaling count as horizontal scaling? | Yes. It adds machines behind the load balancer from rules you define |

## 7. Practice

- Read AWS load balancer documentation and watch a configuration walkthrough.

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 17), Arpit Bhayani, System Design Masterclass (session 2) and Zero To Mastery, System Design + Architecture, part 1.
- **Updated:** 2026-12-21.
- **Added by me:** the advice to keep session state outside the server.

**Next: [Databases](./04-databases.md)**, where does the data live, and what does it promise?

---

[Up one level](./README.md) · [Home](../README.md)
