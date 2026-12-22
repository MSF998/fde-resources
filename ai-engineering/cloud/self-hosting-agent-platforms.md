# Self-hosting agent platforms: who runs what, where data lives, and where trust ends

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #52](./self-hosted-managed-agents.md) (self-hosted Managed Agents)

**Read first:** [Self-hosting observability](../observability/self-hosting-observability.md), [OAuth in depth](../safety/oauth-in-depth.md), [Why Docker helps you scale](../production/deployment-and-cicd.md#why-docker-helps-you-scale), [Always-on agents: permissions](../agents/05-memory/06-always-on-agents.md#4-permissions)

*Question this note answers: what do "control plane", "data residency", "pull-based worker", "tenant", "Helm chart" and "operator RBAC" mean, and how do they shape a decision to self-host an agent service?*

[PR #52](./self-hosted-managed-agents.md) offers three ways to host an agent service and says "one deployment per tenant and per trust level". Both lines assume vocabulary from platform engineering. This note supplies it.

## 1. Three hosting models

| Model | Vendor runs | You run | Example in [PR #52](./self-hosted-managed-agents.md) |
| --- | --- | --- | --- |
| SaaS | Everything | Nothing but your apps | Cloud sandboxes (default) |
| Hybrid | The **control plane**: API, UI, scheduling, stored state | The **data plane**: where your code executes and your files sit | Self-hosted sandboxes |
| Fully self-hosted | Only the software release | Control plane and data plane | Self-hosted Managed Agents |

The **control plane** decides what should happen; the **data plane** is where the work and the sensitive data actually are. Each step down the table gives the client more control and gives them more operating work: patching, backups, monitoring, upgrades.

## 2. Data residency is three questions, not one

**Data residency** means data is stored (and sometimes processed) inside a named country or region, often because a law or contract requires it. Ask separately:

1. **Where is it stored?** Sessions, history, memory stores, logs, backups.
2. **Where does code run?** Tool calls that read client files and networks.
3. **Where is it processed by the model?** In [PR #52](./self-hosted-managed-agents.md) the model still runs at Anthropic or a chosen provider, and every model call carries the conversation so far.

Full self-hosting answers 1 and 2. Question 3 is answered only by the choice of inference provider and region, for example Bedrock in a specific AWS region.

## 3. Push vs pull workers

| | Push | Pull (polling a queue) |
| --- | --- | --- |
| Who connects | Server opens a connection to the worker | Worker connects out to the server and asks "any work for me?" |
| Network | Worker needs an inbound port and a firewall hole | Outbound HTTPS only; nothing listens on the worker |
| Scaling | Server must know every worker's address | Start more workers; they simply poll the same queue |
| Failure mode | Server sees the worker is down | If no worker polls, work waits silently |

**Long polling** means the server holds a poll request open until work arrives or a timeout passes, so idle workers do not hammer it. [PR #52](./self-hosted-managed-agents.md)'s workers pull work using an **environment key**. Because nothing pushes work out, a session with no worker polling "stalls with no error": the queue simply has no reader. Alert on queue age, not only on errors.

## 4. Multi-tenancy and trust boundaries

A **tenant** is one customer or business unit whose data must not mix with another's. A **trust boundary** is any line where the privilege or trustworthiness of data or code changes, such as between your server and code an agent wrote. Two broad designs:

- **Silo:** a separate stack per tenant (own database, keys, network). Isolation comes from the infrastructure.
- **Pool:** tenants share infrastructure and isolation depends on fine-grained checks in code and policy.

AWS's SaaS guidance stresses that authentication and authorisation are not isolation: a logged-in, authorised user can still reach another tenant's data if the design pools it carelessly. [PR #52](./self-hosted-managed-agents.md) states that its environments are not isolation (the server API key reaches all of them), so separate tenants and separate trust levels need separate deployments: a silo.

## 5. Kubernetes and Helm, briefly

**Kubernetes** runs containers across a cluster of machines (**nodes**) and keeps them in the state you declare. Terms you need: a **pod** is one or more containers scheduled together; a **Deployment** keeps N pods running and rolls out new versions; a **Service** gives pods a stable address; a **namespace** groups resources; a **Secret** holds credentials; a **NetworkPolicy** limits which pods may talk to which.

**Helm** packages Kubernetes manifests as a **chart**: templates plus a `values.yaml` of defaults you override. Installing a chart creates a **release**; `helm upgrade` and `helm rollback` change it. [PR #52](./self-hosted-managed-agents.md)'s `cma-sandboxes` chart starts one worker pod per session, which is how "one sandbox per session" becomes real.

## 6. SSO, OIDC and RBAC for operators

**Single sign-on (SSO)** lets staff log in with the company's identity provider (Okta, Entra ID). **OpenID Connect (OIDC)** is the protocol most SSO uses: it sits on OAuth 2.0 and adds an **ID token** saying who the user is (see [OAuth in depth](../safety/oauth-in-depth.md)). **RBAC** (role-based access control) then maps that user to a role, such as [PR #52](./self-hosted-managed-agents.md)'s `developer` and `user`. Keep two audiences apart: **operators** who install and upgrade the platform, and **users** who run sessions. A long-lived admin API key skips SSO entirely, so hold it like a root password.

## Worked example

A hospital group in India wants agents for three teams: radiology report drafting (internal staff, internal data), a patient-facing chatbot (untrusted user input), and a research team that runs third-party code.

1. **Residency:** sessions and logs must stay in India, so self-host the service in an Indian region and route the model to a provider region in India if one offers the model; if none does, write down that prompts leave the country.
2. **Trust levels:** three different trust levels, so three deployments, each with its own PostgreSQL database, server API key and workers.
3. **Workers:** run in Kubernetes namespaces with a NetworkPolicy allowing outbound HTTPS only to the server and the hosts the tools need, one pod per session, and the environment key kept out of reach of the code the agent runs, as [PR #52](./self-hosted-managed-agents.md) advises.
4. **Polling load (illustrative):** 200 idle workers polling every 2 seconds is 200 ÷ 2 = 100 requests per second of empty polls. With a 30-second long poll it is 200 ÷ 30, about 6.7 per second.
5. **Access:** OIDC SSO for the console, `developer` role for the platform team, `user` for clinicians, admin key in the secret manager with two named holders.

**Interview line:** "I split the hosting decision into control plane and data plane, then ask where data is stored, where code runs and where the model processes it. Workers that pull work need no inbound ports, and since environments in one deployment are not isolation, each tenant and trust level gets its own deployment."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Control plane vs data plane? | The plane that decides and stores state vs the plane where work and sensitive data live |
| Does self-hosting the service keep prompts in-country? | No. Each model call carries the conversation to the inference provider |
| Why are pull-based workers firewall-friendly? | They only make outbound connections; nothing listens on them |
| Silo or pool for untrusted code? | Silo: a separate deployment with its own database and keys |
| What does a Helm chart contain? | Templates plus default values that render into Kubernetes manifests |
| What does OIDC add to OAuth? | An ID token that says who the user is |

## Sources

- [Tenant isolation](https://docs.aws.amazon.com/whitepapers/latest/saas-architecture-fundamentals/tenant-isolation.html), SaaS Architecture Fundamentals, AWS.
- [Overview](https://kubernetes.io/docs/concepts/overview/), Kubernetes documentation.
- [Charts](https://helm.sh/docs/topics/charts), Helm documentation.
- [How OpenID Connect works](https://openid.net/developers/how-connect-works/), OpenID Foundation.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
