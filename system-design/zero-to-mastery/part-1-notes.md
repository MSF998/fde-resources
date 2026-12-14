# System design notes: Zero To Mastery Part 1

**Source:** Zero To Mastery, system design, part 1

Main points from the Master the Coding Interview: System Design + Architecture course (lessons 1 to 32), for building and interviews.

## How a request travels

The course walks one big diagram, using Facebook as the example: browser client, DNS, CDN, load balancer, web servers, database, cache, job servers and queues, services, data stores and cloud storage. The first lessons cover the front half.

### Why system design is hard to fake

- Interviewers (senior roles and above only) use it to measure real experience: what you built and what scaling problems you solved.
- It cannot be crammed in isolation like algorithm questions, so learn the principles and the why, then read real engineering articles to build judgment.
- Course goal: a 101 map of the pieces and the questions to ask, not a memorised answer sheet.

### Browser, client and server

- A browser (Chrome, Safari) or a native app is a client. It does not hold a site's files, so it sends a request to a server.
- The server returns a response: HTML, CSS and JavaScript to build the page, or JSON for a piece of it (for example the next posts in a news feed as you scroll).
- One server cannot serve billions of requests, which is why the rest of the diagram exists.

### DNS

- DNS (domain name system) maps a human readable name like facebook.com to an IP address, because machines only use IP addresses.
- Big sites own many IP addresses (many servers), and DNS picks one using the request format and location.
- IPv4 has about 4.29 billion addresses (4.29 x 10^9) and ran short. IPv6 has about 3.4 x 10^38. DNS maintains both and returns the version the request asks for.
- Browser and DNS are the user side of the diagram. Everything after is the application owner's system.

### Web server

- A web server (also called an application server, roughly interchangeable) runs application logic against a database. Logic is your code. The database holds the data, usually outside the server.
- It consumes four resources: storage (disk, long term), memory (RAM, short term and fast), processing (CPU runs the logic) and network speed.
- Traffic consumes these. To add capacity you scale.

### Vertical vs horizontal scaling

|  | Vertical | Horizontal |
| --- | --- | --- |
| What | Add resources to one server (more disk, RAM, CPU, network) | Clone the server many times |
| Database | Same one | Clones share one database (data is not duplicated), only the application logic is cloned |
| Catch | Ceiling of one machine, single point of failure | Needs something to spread the traffic: a load balancer |

### Load balancer

- It is the entry point and traffic cop. Clients talk to it, not to the servers, and it spreads requests across the clones.
- Without it one server (say A) gets most requests and falls over.
- Common strategy: round robin, go through the server list in order (A, B, C, A, B, C). It assumes equal latency and equal servers. Real requests differ, so smarter strategies come later.
- If a server goes down, the load balancer stops routing to it and spreads load over the rest. Spinning up new clones is sometimes its job, sometimes not.
- Latency is the round trip time from request to response (the course uses 20 ms as an example).

### Session persistence (sticky sessions)

- Chat or a scrolling feed needs the same server to keep serving a client, because that server knows the session state.
- The load balancer remembers which client is locked to which server and forwards every request there, even if that server already has more traffic.
- If that server dies, another takes over, but it must catch up on the session. Session state can be kept on the client (sent with each request) or at the load balancer. The user sees a delay. Goal: minimise how often this happens, not eliminate it.

**Interview line:** "DNS turns the name into an IP, the load balancer is the single entry point that spreads traffic and drops dead servers, the web servers run the same application logic against a shared database, and where I need sessions I make them sticky or store the state outside the server."

## Databases, caching, jobs and queues

### Web server and database

- Business logic is the code that delivers behavior for the user (the request, their data, their interaction). Application logic is code that is not driven by a user request, such as background work. Definitions vary by team, so be ready to say which you mean.
- The database stores and retrieves data. Retrieval gets slow as data grows to millions or billions of rows, so the database call is usually the most latency heavy step in a request. Storing is also slow, but the server usually does not block waiting on it.
- After fetching, the server reshapes the data into the response format the client needs.
- Many users ask for the same thing (for example the latest posts for North America) and each request repeats the same slow database work. That repeated work is what a cache removes.

### Caching

|  | Database | Cache |
| --- | --- | --- |
| Holds | All the data, billions of entries | A small hot subset, hundreds of thousands to low millions |
| Optimised for | Capacity and durability | Speed of retrieval |

- Flow: the web server checks the cache first. On a miss it queries the database, builds the response, writes it into the cache (in parallel with replying to the client) and returns. The next request for the same data is a cache hit and skips the database.
- Cache high impact data that many users share, such as region wide posts, not posts tailored to one user's few friends.
- Cached data is only good "within a specific amount of time" and "as long as that data is still relevant", so it needs expiry (a TTL).
- Use a cache anywhere work is expensive and repeated. Speed is, after reliability and availability, the main thing you design for.

### Jobs and job servers

- A job is a unit of work done in the background, independent of any user request. Example: fetch the latest articles from one news source and store them in the database, so the feed stays fresh.
- Job servers run application logic (not user driven business logic). Web servers serve users, job servers keep the data and system up to date.
- What counts as one unit is a design choice. One source per job, or all sources in one job. Decide using how long it takes, how big it is and where it can fail. Smaller jobs fail and retry more cheaply.

### Queues and priority queues

- A job queue holds jobs until a job server takes them. A queue is first in, first out (FIFO), like a line at a door.
- A priority queue adds a priority number per job. Highest priority goes first, and ties are broken by FIFO. Example: news P2, magazine P1, blog P2 runs magazine, then news, then blog.
- Something has to put jobs on the queue. Often a web server (or any application server) does it, for example a cron job that enqueues work every day at 12:01 a.m.

**Interview line:** "Reads that repeat go through a cache with a TTL, anything slow or non user facing goes onto a queue for job servers, and I size a job so that a failure only costs me one small retry."

## Services, data, cloud storage and CDN

### Services

- A service is a self-contained deliverable system that does one thing well (one domain), like a small project of its own. A system built as a composition of such services is a microservice architecture.
- Facebook example: authentication, news feed, messenger, communities are separate features that can each become their own service.
- Each service is built from the same parts as the main diagram (load balancer, web servers, database, cache, job queue and job servers where needed).
- Benefits: teams focus on one domain, services scale and improve independently, and other services can rely on them. Authentication is almost always its own service.

### Access token flow between services

1. Browser sends a login request. Load balancer sends it to a web server, which routes it to the authentication service (email and password checked against a users database).
2. The authentication service returns an access token. The browser stores it.
3. Every later request (for example get posts) carries the token. The web server asks the authentication service to verify it. The token may be returned with permissions attached.
4. Only then does the web server pass the request to the news feed service, which returns the posts for that user. User A cannot read user B's data because the token says what they may access.

### Data hose and data warehouse

- Companies collect user behaviour (clicks, searches, payments) to understand users and improve the product. Google Analytics is one way. Rolling your own uses a data hose and a data warehouse.
- Events come from the web server's business logic or straight from the front end into the **data hose** (the entry point for raw events).
- The hose reshapes the data into a storable format. Both the raw and the reshaped versions go into the **data warehouse** (a storage solution, similar to a database).
- These are common at scale but not strictly required for a system to work.

### Cloud storage

- A backup location in the cloud (AWS S3 bucket is the example), separate from your own machines. Everything in the diagram can run self-hosted or on a cloud provider, the design is the same.
- It can back up anything you store: database data, warehouse data, app files (the JS, HTML and CSS you send to browsers) and media files (images, audio, video), usually in a blob store.

### CDN (content delivery network)

- Problem: the origin server (say in the UK) is far from a user (say in Canada), so every request pays long travel latency.
- A CDN keeps copies of the files on edge servers around the world. DNS works with the CDN to hand the user the nearest edge server's IP, so the request never reaches the origin.
- Tradeoffs: you pay for it, and edge servers must be updated whenever the origin's files change. Worth it for large, global usage. Most companies launch regionally first and add a CDN later.

**Interview line:** "I split features by domain into services, keep authentication separate and pass an access token with permissions between them, send analytics through a hose into a warehouse, back everything up to cloud storage, and put static files on a CDN when users are global."

## Availability and reliability

### Goal of system design

- Build systems that meet business needs in a coherent, efficient, organised way by designing three things: **architecture, interfaces and data**.
- The two principles behind most decisions: **availability** and **reliability**. System design is about making the solution accessible and working, which is separate from product design (is the product good for the user).
- Interview reality: it tests whether you have worked on large distributed systems. Experience cannot be taken second hand, but the course gives a framework for reading real articles and talks.

### Availability

- Percentage of a time period the system is up and doing its job.
- Formula: availability = uptime / (uptime + downtime).
- Example: 300 hours up, 15 hours down, 315 total: 300 / 315 = 0.952, so 95.2%.

| Nines | Availability | Allowed downtime per month (course figure) |
| --- | --- | --- |
| 1 | 90% | 72 hours |
| 2 | 99% | about 7 hours |
| 3 | 99.9% | about 43 minutes |
| 4 | 99.99% | about 4 minutes |
| 9 | 99.9999999% | 2.6 milliseconds |

- Each extra nine costs a lot more. Most companies aim for 2 to 4 nines. Cloud providers' services sit around 2 to 4 nines. Go higher only when lives depend on it (for example life support devices).
- Rows for 2 to 4 nines are my own calculation from the formula (30 day month), the course only states 1 nine and 9 nines.
- Over a year the downtime allowance is larger, and above 4 nines it becomes tiny.

### Reliability

- Reliability is about whether the system crashes or errors while in use.
- Measured by mean time between failures (MTBF) = total time in service / number of failures. Example: 300 hours and 5 failures gives 60 hours between failures.
- Failures are inevitable (crashed servers, bugs, corrupt data, network faults, overheating). You raise reliability with fault tolerance and redundancy, which also help availability. The instructor ranks availability as the more important of the two.

**Interview line:** "Availability is uptime over total time and I pick the nines the business needs because every nine costs more. Reliability is mean time between failures, and I improve both with redundancy and fault tolerance."

## Networking: OSI, TCP/IP, TCP, UDP, proxies

Networking is a deep field of its own. For system design you need the model, the TCP vs UDP choice and proxies. It helps you read articles and talk to network engineers and vendors, and understand where attacks and faults happen.

### OSI model (7 layers, any two systems)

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

### TCP/IP model (4 layers, the internet)

- Application (OSI 5 to 7 combined), Transport, Internet, Network access (OSI data link plus physical).
- IP handles addressing (where to send). TCP handles making sure everything arrives. The two protocols that matter for web design are TCP and UDP, both sitting on IP.

### TCP: connection oriented, guaranteed delivery

- Two way connection, data flows both ways (requests and responses). Data is split into chunks that may take different paths. The receiver asks again for any missing piece and puts the pieces back in order.
- **Three way handshake** with a random initial sequence number (ISN) on each side:
  1. Client sends SYN with its ISN, X.
  2. Server acknowledges X + 1 (ACK) and sends its own SYN with ISN Y.
  3. Client acknowledges Y + 1. The session is now established and data is tagged with these numbers so each side knows which session and order it belongs to.
- The connection closes only when all data has arrived. HTTP and HTTPS run on TCP, because a web page that arrives with missing chunks of its JavaScript would not work.

### UDP: connectionless, fast, no guarantees

- No handshake, no session. The client sends one request, then the server keeps sending data and does not care whether it arrives. No retransmission.
- Use it when speed matters more than completeness: live streaming, video streaming, VoIP. A small glitch is fine, being live is not negotiable.
- Rule of thumb: need guaranteed data, use TCP. Need speed and can lose some data, use UDP. Most web systems use TCP.

|  | TCP | UDP |
| --- | --- | --- |
| Connection | Yes (handshake) | No |
| Delivery guaranteed | Yes, with retransmission | No |
| Speed and overhead | Slower, more overhead | Faster, lighter |
| Typical use | HTTP, HTTPS, web pages, files | Live streaming, VoIP |

### Proxies

- **Forward proxy**: sits on the client side between clients and the internet. Servers see requests coming from the proxy, not the client. It can hide client details, modify requests and block sites (companies and schools use it).
- **Reverse proxy**: sits on your side, in front of your servers. The internet sees only the proxy, so it hides server details, and it can also cache responses and add security.
- Many load balancers are reverse proxies (nginx is the example). A reverse proxy also helps with a single server (caching, hiding the server), while a load balancer only makes sense with several servers. From here on the course says "load balancer" meaning a reverse proxy in that role.

**Interview line:** "TCP when delivery must be complete and ordered (the web, APIs), UDP when low latency beats completeness (live video, VoIP). I put a reverse proxy such as nginx in front of the servers to balance load, cache and hide the backend."

## Load balancing strategies, clustering, CAP, ACID and BASE

### Load balancing strategies

Servers behind a load balancer do not know about each other, which keeps load balancing simple. Strategies are chosen with that in mind.

| Strategy | How it works | Notes |
| --- | --- | --- |
| Round robin | Send each request to the next server in the list | Simple, but assumes servers and requests are equal |
| Weighted round robin | Each server gets a weight (more resources, higher weight). Server 1 weight 3, server 2 weight 2, server 3 weight 1 means 3, 2, 1 requests per cycle | Good for unequal servers. Also lets you A/B test by sending most traffic to a server with the new build |
| Least connections | Send to the server with the fewest active connections or requests | Ties can fall back to round robin. Strategies can be combined |

- Many other algorithms exist. These are the common ones.

### Single point of failure

- A single load balancer is a single point of failure: if it crashes the whole system is down.
- Fix: a redundant backup load balancer (passive until the primary fails). It costs more and adds complexity, but you almost always want it unless traffic is very low. Hunt for single points of failure and add backups.

### Clustering

- Clustering is used together with load balancing, not instead of it. Zoom into one "server" in the diagram: it is really a cluster of nodes that act as one entity with one shared IP address.
- One node is the leader. Requests go to it and it spreads them to the other nodes.
- Unlike load balanced servers, cluster nodes **know about each other and keep syncing state**, so if one dies another picks up its work with little delay. All nodes are identical.
- Active and passive nodes: some nodes take traffic, passive ones stay in sync and take over on failure. Saves cost compared with running everything active.

|  | Load balancing | Clustering |
| --- | --- | --- |
| Servers aware of each other | No | Yes, constantly syncing state |
| Where | In front of the servers | Inside one logical server |
| Goal | Spread requests | Work as one unit with fast failover |

### Databases in system design

- Most of system design is about data: its shape, where it is stored, how fast it comes out, how reliable it is. You must be able to say which database and why, and when you need a relational one.
- A database can also be a single point of failure, so plan scaling, sharding, replication and backups. Redis is the cache layer database.
- The course points to a separate SQL and databases bootcamp for depth (history of data, SQL basics, database design, landscape, performance and security, Redis).

### CAP theorem

- A distributed system can guarantee only two of **C**onsistency, **A**vailability and **P**artition tolerance.
- A partition is a break in communication between nodes. In a distributed system the network can always fail, so **partition tolerance is a must**. The real choice is CP or AP.
- **Consistency**: every node shows the same data. Bank example: Sarah has $1,000, Matt has $0. She sends Matt $100. A consistent system updates all three database nodes before the transaction counts as complete, so every ATM shows $900 and $100.
- **Availability**: every request gets a response even during a partition, possibly stale. In the example, an ATM on a cut off node still shows Matt $0. A system that prefers consistency would return an error or say the system is down.
- **CP**: refuse or error rather than serve stale data. **AP**: always answer, fix up later. **CA** only exists with a single node (not distributed, so no partitions).
- CP or AP depends on the problem and drives the choice of SQL or NoSQL.

### ACID (relational / SQL databases)

- **Atomic**: a transaction is all or nothing. If crediting Matt fails, Sarah's debit is rolled back.
- **Consistent**: each transaction leaves the database valid and all nodes in agreement, with no broken rules.
- **Isolated**: concurrent transactions cannot see each other's half finished state, as if they ran one after another (a total of all accounts must read $1,000, never $900 mid transfer).
- **Durable**: once a transaction completes it survives a crash.

### BASE (NoSQL databases)

- **Basically available**: always returns data, fresh or stale.
- **Soft state**: state is in flux while nodes catch up.
- **Eventually consistent**: nodes converge later, not at the moment of the write.
- The course names Cassandra, Redis and MongoDB as BASE style NoSQL. (Note: this is the course's simplification. Some NoSQL stores, MongoDB included, now offer ACID transactions.)

| Choose | When |
| --- | --- |
| ACID / SQL (CP leaning) | Money, orders, anything where wrong or stale data is unacceptable |
| BASE / NoSQL (AP leaning) | Messaging, feeds, anything where availability and fast scaling beat freshness |

- Availability first systems scale out faster. SQL can scale too, but consistency makes it harder.

**Interview line:** "Partitions will happen, so I choose between consistency and availability per use case: payments go ACID and consistent, feeds and chat go BASE and eventually consistent. I remove single points of failure with a backup load balancer and clusters that sync state."

## Interview Q&A

| Question | Short answer |
| --- | --- |
| What happens when you type facebook.com? | DNS maps the name to an IP (nearest edge if there is a CDN), the browser sends a request to the load balancer, a web server runs the logic against the database or cache, and returns HTML, CSS and JS or JSON. |
| Vertical vs horizontal scaling? | Vertical adds resources to one server (ceiling, single point of failure). Horizontal clones servers behind a load balancer and shares one database. |
| What does a load balancer do and which strategies exist? | Entry point that spreads requests and skips dead servers. Round robin, weighted round robin (unequal servers, A/B tests), least connections. |
| How do you handle sessions with multiple servers? | Sticky sessions at the load balancer, or keep session state on the client or in a shared store so any server can take over (with some catch up delay). |
| Why add a cache and what are the risks? | Avoids repeating slow database work for shared hot data. Needs a TTL because data can go stale, and it holds only a small subset. |
| Job server vs web server? | Web servers run user driven business logic. Job servers run background application logic, fed by a queue, so slow work does not block users. |
| Queue vs priority queue? | Queue is FIFO. Priority queue sorts by priority first, then FIFO within the same priority. |
| What is a service and why split by domain? | A self-contained system for one domain (auth, news feed). Teams and scaling are independent, and services reuse each other, for example auth verifying access tokens. |
| How does an access token flow work? | Login goes to the auth service, which returns a token. Each request carries it, the web server has auth verify it (with permissions) and then calls the target service. |
| What does a CDN do and when is it worth it? | Serves files from edge servers near users to cut latency. Costs money and needs cache updates, so use it for global traffic. |
| How do you calculate availability? | Uptime / (uptime + downtime). 300 up and 15 down gives 95.2%. Each extra nine costs more, most aim for 2 to 4. |
| What is MTBF? | Total time in service / number of failures. 300 hours and 5 failures is 60 hours. |
| TCP vs UDP? | TCP: handshake, ordered, guaranteed, retransmits (web, APIs). UDP: no connection, no guarantee, faster (live video, VoIP). |
| Explain the TCP handshake. | Client SYN with ISN x, server ACK x+1 and SYN with ISN y, client ACK y+1. Then data flows with those numbers. |
| Forward vs reverse proxy? | Forward sits in front of clients and hides them. Reverse sits in front of servers and hides them, caches and often acts as the load balancer (nginx). |
| Load balancing vs clustering? | Load balanced servers are unaware of each other. Cluster nodes act as one unit, know each other and sync state for fast failover. |
| What is a single point of failure and how do you fix it? | One component whose failure takes the system down (load balancer, database). Add redundant, passive backups. |
| Explain CAP. | Pick two of consistency, availability, partition tolerance. Partitions are unavoidable in distributed systems, so choose CP (error rather than stale) or AP (answer, maybe stale). |
| ACID vs BASE? | ACID (atomic, consistent, isolated, durable) for relational and money. BASE (basically available, soft state, eventually consistent) for NoSQL where availability matters more. |
| How would you choose SQL or NoSQL? | Financial or transactional data: SQL and ACID. Messaging, feeds, fast horizontal scale: NoSQL and eventual consistency. |

## Notes

- The archive is Part 1 of the course (lessons 1 to 32). The ZTM SQL and databases bootcamp is recommended before the CAP lessons.
- Lesson 24 (break and Discord exercise), 31 (wrap up) and 32 (thank you) contain no technical content.
- Course figures not verified outside the transcripts. Downtime rows for 2 to 4 nines in the availability table were calculated by me.
