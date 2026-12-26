# Firecracker vs gVisor: choosing the sandbox for agent code

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every agent I build ends up running code it wrote or fetched: EricaAgent's tools, a ServiceNow ticket agent that runs a diagnostic script, a coding agent in my portfolio. "How would you sandbox the agent's tool calls?" is a standard FDE interview question, and "put it in a container" is the weak answer. This note gives me the two real options, what each one isolates, where each breaks (Docker inside, GPUs, pause and resume), which providers use which, and the 2026 escapes that show neither is perfect. It also fixes a number I had marked unchecked in [authorising agent actions](./authorising-agent-actions.md#5-sandbox-isolation-levels): Firecracker's published boot figure is up to 125 ms, not "about a second".

**Source:** [Firecracker vs. gVisor for AI agent sandboxes](https://e2b.dev/resources/firecracker-vs-gvisor-for-ai-agent-sandboxes), Vaish Puri, E2B, 17 December 2026. Text, all three tables and the code samples read in full; the thumbnail, a customer video clip and images could not be viewed. E2B sells Firecracker sandboxes, so read the recommendation with that in mind. Picked for the daily AI engineering reading list, 26 December 2026.

**Read first:** [network basics for security](./network-basics-for-security.md), [authorising agent actions](./authorising-agent-actions.md) (section 5, sandbox isolation levels), [incidents and vulnerability IDs](./incidents-and-vulnerability-ids.md) (for the CVEs below)

*Question this note answers: when an agent runs untrusted code, should each sandbox be a Firecracker microVM or a gVisor container, and what does each choice cost?*

## The idea in one paragraph

A plain container shares the host kernel, so one kernel bug is "one system call away from host compromise". Two stronger options exist. **Firecracker** is a small Rust virtual machine monitor on Linux KVM: each sandbox is a microVM that boots its own guest kernel, behind hardware virtualisation plus a jailed VMM process. **gVisor** is an application kernel: its Sentry (written in Go) reimplements the Linux system call interface in user space, so the container never talks to the host kernel directly. Firecracker gives full Linux compatibility but needs KVM; gVisor runs on any Linux host and supports NVIDIA GPUs today, but implements only part of Linux.

## How each one isolates

| | Firecracker | gVisor |
| --- | --- | --- |
| Boundary | Hardware virtualisation; separate guest kernel | User-space kernel (the Sentry); no guest kernel |
| Second layer | The VMM is confined with seccomp, cgroups, namespaces and the jailer | The Sentry makes only a short list of host calls; file access goes through the **Gofer** process; own network stack |
| What an attacker faces | KVM and a few virtio devices | The Linux syscall API, reimplemented in memory-safe Go |
| Shipped as | A VMM you drive through an API | `runsc`, an OCI runtime (drop-in for Docker or Kubernetes) |
| Platforms | Linux with KVM, best on bare metal | Systrap (default since mid-2023, works inside VMs), KVM (best on bare metal); ptrace is no longer supported |
| Networking | No filtering: egress rules must be enforced on the host | Its own network stack |

## At a glance (the article's table)

| | Firecracker | gVisor |
| --- | --- | --- |
| Start time | Up to 125 ms (1 vCPU, 128 MiB, minimal kernel, metal hosts) | No published figure |
| Memory overhead | VMM threads up to 5 MiB in that setup | No published figure |
| Linux compatibility | Full Linux kernel | 295 of 385 amd64 system calls, fully or partly; no ext4 or other block filesystems, partial iptables, `io_uring` off by default, no KVM inside |
| Docker inside | Runs unmodified, given the right guest kernel | Needs flags: `--net-raw`, `--allow-packet-socket-write` for Docker 28+, iptables off, a tmpfs at `/var/lib/docker` for Docker 29 |
| Pause with memory | Full snapshots generally available since v1.13.0; incremental snapshots in preview | `runsc checkpoint` saves processes, memory, open files, sockets and GPU memory (via cuda-checkpoint) |
| GPU | Passthrough in preview (KVM hosts only, no snapshots while a device is attached) | T4, A100, A10G, L4 and H100 through nvproxy |
| Host | Linux with KVM. On AWS, Nitro Sandboxes also work but cannot be paused or snapshotted | Any Linux host |

Recent Firecracker versions: 1.13.0 added an optional PCI transport, 1.16.0 PCI hotplug (developer preview), 1.19.0 VFIO passthrough (preview).

## Compatibility is the agent problem

A fixed service runs a known set of system calls. An agent installs whatever packages the task needs and may run a database, a test suite or a Docker build, so an unimplemented syscall shows up as a strange failure mid-task. A full guest kernel avoids that. gVisor's coverage keeps growing (a September 2026 demo ran systemd, PostgreSQL, Docker and GNOME apps), but gaps remain. Google Cloud Run shows the trade-off in one product: gVisor in its first execution environment, a microVM in its second.

## Security: neither is perfect (2026)

| Runtime | Issue | What happened |
| --- | --- | --- |
| Firecracker | PwnEscape, October 2026 | A host kernel bug in the virtio-net/TAP path gave host root. The proof of concept ran **without the jailer**. AWS said Lambda and Fargate were not affected |
| Firecracker | CVE-2026-122192, November 2026 | v0.23.0 to v1.16.1, in VMs restored from snapshots with the file memory backend plus balloon or virtio-mem. Fixed in v1.16.2 and v1.17.0. E2B says its restore path uses userfaultfd and was not exposed |
| gVisor | CVE-2026-96812, September 2026 | A `/dev/cuse` node passed through by the Gofer gave host root on hosts with CUSE enabled. Fixed in a commit |
| gVisor | systrap and directfs chain, December 2026 | Three systrap bugs and one directfs bug, reachable from a malicious image under default config. Release-20261130.0 blocks the chain; the researchers say the directfs fix is incomplete |

**Copy Fail** (CVE-2026-31431, April 2026): an `AF_ALG` flaw lets an unprivileged process write into the page cache. Plain containers are exposed because the page cache is shared with the host. In Firecracker the damage stays inside one guest (and E2B's guest kernels never enabled the crypto options it needs); in gVisor the Sentry handles the socket call in user space.

**Patch policy:** Firecracker backports security fixes to its supported release lines. gVisor backports sandbox-escape fixes to a pinned release date, but a build pinned to one exact version never gets them. So pin to a release line, not an exact build.

Lessons I take from the table: run the jailer, enforce egress on the host, turn off host features the sandbox doesn't need (CUSE), and track the runtime's release line like any other dependency.

## Read the start-up numbers carefully

Firecracker's 125 ms excludes starting the VMM process (6 to 60 ms, about 12 ms typical), VM configuration, networking, init, your application and network latency. The 5 MiB excludes guest memory. Snapshot restore time depends on memory size, storage speed and access pattern. gVisor's checkpoint post restored a 2 GiB Python process in 939 ms from a cold disk and 71 ms from page cache (median of 32 runs). The article's advice, which I agree with: measure time from API call to first output, cold and from snapshot, at p50 and p99, on each provider you are comparing.

## Who uses which (as the article states it, not verified)

| Runtime | Providers |
| --- | --- |
| Firecracker | E2B, AWS Lambda, Fly.io Machines and Sprites, Vercel Sandbox |
| gVisor | GKE Sandbox, Anthropic's claude.ai code execution, OpenAI's higher-risk code execution, Beam agent sandboxes |
| Mixed | Modal (gVisor by default, a Cloud Hypervisor VM for some workloads, GPU sandboxes on gVisor only); Cloud Run (gVisor gen 1, microVM gen 2); Northflank (Kata with Cloud Hypervisor) |

AgentCore Runtime, which EricaAgent targets, also gives each session its own microVM ([AgentCore Runtime](../cloud/amazon-bedrock/agent-core-runtime.md)).

## How to check the boundary yourself

The article's snippet creates an E2B sandbox, runs `uname -r` (it prints the **guest** kernel release, not the host's, which proves a separate kernel), starts a background counter, pauses the sandbox, reconnects, and sees the counter continue from where it stopped. That only works because pause saves memory, not just the filesystem.

## Choosing

| Pick Firecracker when | Pick gVisor when |
| --- | --- |
| The agent runs Docker, databases or system services | You deploy on Kubernetes (RuntimeClass) |
| The toolchain changes per task | Hosts have no KVM (ordinary cloud VMs) |
| You need kernel features gVisor lacks | You need NVIDIA GPUs in production today |
| You want pause and resume with memory, no GPU | The toolchain is fixed and tested |

For a ServiceNow ticket agent that runs short, known diagnostic scripts, gVisor on the existing Kubernetes cluster is enough. For a coding agent in my portfolio that runs test suites and Docker builds, a microVM per session is the safer default. This mapping is my own, not the article's.

## Limits of the evidence

- Vendor content from a Firecracker provider; the recommendation (Firecracker for every agent) matches what E2B sells.
- The provider attributions and CVE details come with the article's own citations, which I did not open.
- No head-to-head benchmark: gVisor publishes no start-up or memory figure, so the "at a glance" numbers are not like for like.

**Interview line:** "A container shares the host kernel, so for agent code I use a stronger boundary. Firecracker gives each session its own guest kernel behind KVM: full Linux, Docker works, pause with memory, but it needs KVM hosts. gVisor reimplements syscalls in user space: runs anywhere and supports GPUs, but only part of Linux. Either way I run the jailer or equivalent, enforce egress on the host, and track the runtime's patches."

## Interview question

*Your client's agent writes and runs Python against their data, and they want it on their existing Kubernetes cluster on cloud VMs. How do you sandbox it?*

Answer outline: plain containers aren't enough because they share the kernel; cloud VMs usually lack nested KVM, so gVisor via a RuntimeClass is the practical fit; check the agent's package needs against gVisor's syscall gaps in a test run; add an egress allowlist and no route to the metadata service; no secrets inside the sandbox; pin gVisor to a release line and patch; if the agent needs Docker or full Linux later, move to microVMs on bare-metal or a managed sandbox provider; measure p50 and p99 time to first output before promising latency.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why not a plain container? | It shares the host kernel; one kernel bug escapes |
| What is Firecracker? | A Rust VMM on KVM; each microVM has its own guest kernel |
| What is gVisor? | A user-space kernel (Sentry, in Go) that reimplements Linux syscalls; ships as `runsc` |
| Which needs KVM? | Firecracker. gVisor runs on any Linux host |
| Which supports GPUs today? | gVisor (nvproxy); Firecracker passthrough is a preview |
| Docker inside? | Unmodified in Firecracker; extra flags in gVisor |
| Published Firecracker boot time? | Up to 125 ms, excluding VMM start, networking, init and your app |
| One lesson from PwnEscape? | Its proof of concept ran without the jailer; run the jailer |

## Sources

- [Firecracker vs. gVisor for AI agent sandboxes](https://e2b.dev/resources/firecracker-vs-gvisor-for-ai-agent-sandboxes), Vaish Puri, E2B, 17 December 2026. All numbers, CVEs and provider names are from the article. The ServiceNow and portfolio mapping, the lessons after the security table, the interview line and question are my own.

---

[Safety](./README.md) · [Home](../../README.md)
