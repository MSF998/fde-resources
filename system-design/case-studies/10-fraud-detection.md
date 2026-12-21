# Case study: Fraud detection

**You are here:** case study 10 of 12 in the [system design path](../README.md#the-path). Before: [Pastebin and Gists](./09-pastebin.md). Next: [Recommendation engine](./11-recommendation-engine.md).

**Diagram: Fraud detection**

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

**Problem:** before a bank transfer completes, check if it's fraudulent. If suspicious, notify or call the customer (for large amounts, support confirms by phone; for small ones, an SMS); the transfer proceeds only when confirmed. Goal: see where big data tools fit and what problem they solve.

**Transaction path**

- Storage: a transactions table (source account, target account, amount, status, plus metadata like IP, region, location, target bank). Status moves through states (initiated, blocked, detected as fraud, allowed, done). An inserted row does not mean money moved. Relational is fine, sharded on source account (no cross-account joins or foreign keys needed), with manual sharding if required.
- Transaction API (load balancer plus API servers) registers the transaction, then calls the fraud detection service synchronously with the transaction and its features. The service must answer within 200 ms. If not fraud, the API completes the transfer; if fraud, support is notified and the transfer is held or aborted.

**Algorithm: random forest**

- The synchronous call needs a simple, fast algorithm. A decision tree asks successive questions (amount above a threshold? international? unusual hour?), built automatically using entropy. A random forest is many trees each built on different feature subsets (e.g. location and time; location and bank; time, user and bank); a transaction runs through every tree and the majority vote decides.

**Where the training data comes from**

- The only reliable labels come from customer support: when a customer reports fraud, support records it in the customer support database (tickets and notes).
- A distributed job (Apache Spark) periodically reads the support database and the transactions database (a single machine would be too slow at millions of customers), joins and cleans them into structured records: each transaction's features, whether it was fraud, and correspondence keywords, and writes them to S3.
- A second Spark job using MLlib (Spark's machine learning library) trains the decision trees on the S3 data and writes the model back to S3.

**Serving the model**

- A model is just a serialized file (here the serialized trees). When a fraud detection server boots, it loads the model file from S3, rebuilds the trees in memory, and exposes an API that classifies a transaction in a few milliseconds. If fraudulent, it notifies customer support and tells the transaction API.
- Flow recap: transaction API writes an entry, calls the fraud service, which uses the in-memory model; training happens offline and continuously via Spark and S3.

**Note:** real banks may use deep learning; the algorithm changes, but the architecture (labels from support, batch training on big data tools, model stored on S3, in-memory serving behind a synchronous API with a latency budget) stays much the same.

**Exercise from the source:** write a small Spark job (in PySpark) that extracts database data into multiple JSON files on local disk; learn how random forest classifies; explore Spark with MLlib for training.

**Interview line:** "The transaction API calls a fraud service synchronously within a 200 ms budget; the service holds a random forest in memory loaded from S3. Training runs offline in Spark and MLlib on data joined from the transactions and customer support databases, with labels from support tickets, and writes the model back to S3."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why must the fraud algorithm be fast? | It is called synchronously inside the transfer, with a 200 ms limit |
| What is a random forest? | Many decision trees on different features, decided by majority vote |
| Where do fraud labels come from? | Customer support tickets that mark transactions as fraud |
| Why Spark here? | The data is too large for one machine; distributed join and training |
| What is Spark MLlib? | Spark's library for distributed machine learning |
| What is a model file? | A serialized structure (e.g. the trees) a server loads into memory |
| Why S3 in the middle? | A central store for training data and models that all jobs and servers share |
| Does an inserted transaction row mean money moved? | No, only status done does |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 34).
- **Updated:** 2026-12-21.

**Next: [Recommendation engine](./11-recommendation-engine.md)**, clustering and precomputed lists.

---

[Up one level](./README.md) · [Home](../../README.md)
