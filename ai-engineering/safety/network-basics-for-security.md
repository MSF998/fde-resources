# Network basics for security: which addresses are "inside", what listens where, and what sits in front

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Not checked against a source:** Docker port publishing bypassing ufw, and the default redirect behaviour of Python `requests` and `httpx` come from general knowledge, not from the sources below. Confirm before quoting them.

**Needed for:** [PR #39](../observability/self-hosted-langfuse.md) (self-hosted Langfuse), [PR #41](./ssrf-in-mcp-servers.md) (SSRF in MCP servers), [PR #42](./mcp-oauth-across-clients.md) (MCP OAuth across clients), [PR #45](./litellm-key-exposure.md) (LiteLLM key exposure)
**Read first:** [System design: client, server and DNS](../../system-design/02-networking-and-http.md#1-client-server-and-dns), [System design: proxies](../../system-design/02-networking-and-http.md#5-proxies), [HTTP](../../backend/http.md)

*Question this note answers: when a security write-up says "loopback only", "non-global address", "behind a reverse proxy" or "the WAF can drop it", what exactly does that mean?*

## 1. IP addresses and CIDR blocks

An **IPv4 address** is 32 bits, written as four numbers from 0 to 255 (`10.1.2.3`). An **IPv6 address** is 128 bits, written in hex groups (`fe80::1`, where `::` means "a run of zeros").

**CIDR notation** names a block of addresses: `10.0.0.0/8` means "the first 8 bits are fixed, the other 24 can be anything", so 2^24 = 16,777,216 addresses. A bigger number after the slash means a smaller block (`/32` is one address).

Not every address is reachable from the internet. The IETF and IANA keep a registry of **special-purpose** blocks. The ones security notes keep mentioning:

| Block | Name | What it means in practice |
| --- | --- | --- |
| `10.0.0.0/8`, `172.16.0.0/12` (172.16.0.0 to 172.31.255.255), `192.168.0.0/16` | Private (RFC 1918) | Used inside offices, home networks and cloud VPCs. Not routed on the public internet |
| `127.0.0.0/8` (usually `127.0.0.1`), IPv6 `::1` | Loopback | "This same machine". Traffic never leaves the host. `localhost` normally resolves here |
| `169.254.0.0/16`, IPv6 `fe80::/10` | Link-local | Only valid on the directly attached network. Cloud providers put the instance metadata service at `169.254.169.254` (see [note 17](./ssrf-and-confused-deputy.md)) |
| `100.64.0.0/10` | Shared address space | Carrier-grade NAT. Not private by RFC 1918, but also not global |
| `0.0.0.0/8` | "This network" | As a destination it often ends up meaning the local host |
| `::ffff:a.b.c.d` | IPv4-mapped IPv6 | The same IPv4 host written as IPv6, a common way past naive blocklists |

**Global** means "globally reachable" in the registry. When [PR #41](./ssrf-in-mcp-servers.md)'s sketch calls `ipaddress.ip_address(a).is_global`, it rejects every row in this table in one check, which is safer than listing ranges by hand. Simplification: libraries differ on edge cases (older Python versions handled IPv4-mapped IPv6 differently), so test the exact cases you care about.

## 2. Ports and binding: loopback vs 0.0.0.0

A service **listens** on an address and a **port** (a number from 1 to 65535 that picks which program gets the traffic). **Binding** is choosing that address:

| Bind address | Who can connect |
| --- | --- |
| `127.0.0.1:3000` | Only processes on the same machine |
| `0.0.0.0:3000` (IPv6 `[::]`) | Anyone who can reach any of the machine's addresses, unless a firewall blocks them |
| `10.0.1.5:3000` (one private interface) | Machines that can reach that private network |

This is why [PR #39](../observability/self-hosted-langfuse.md) binds every Langfuse part to loopback and lets only Caddy listen publicly, why [PR #43](./mcp-inside-mysql.md)'s MCP endpoint refuses a non-loopback bind without TLS and a token, and why [PR #52](../cloud/self-hosted-managed-agents.md)'s server defaults to `127.0.0.1:8400`. Two cautions:

- **Loopback is not a full security boundary.** Any process on the host can reach it, including a coding agent with a shell ([PR #47](./agent-privilege-escalation.md)) or a server that is tricked into fetching a URL (SSRF). A browser can also be tricked into reaching it with DNS rebinding, which is why the MCP spec tells local HTTP servers to bind to `127.0.0.1` and to validate the `Origin` header.
- **Container port publishing can surprise you.** Docker's `-p 9002:9002` listens on all interfaces by default and its firewall rules can bypass host tools such as ufw. Write `-p 127.0.0.1:9002:9002` when only the host should reach it.

## 3. Reverse proxy and TLS termination

A **reverse proxy** (Caddy, nginx, a cloud load balancer) accepts connections from the internet and forwards them to your service, which you already met in the ZTM notes. For security it adds three jobs:

- **TLS termination:** TLS is the encryption behind HTTPS. The proxy holds the certificate, decrypts the request, and forwards plain HTTP to the backend. That hop is fine on loopback; across a network you re-encrypt or use mutual TLS (both sides present certificates). Caddy obtains and renews certificates automatically, which is why [PR #39](../observability/self-hosted-langfuse.md) uses it.
- **A single front door:** headers, size limits, rate limits and logging live in one place, and backends stay unreachable directly.
- **Forwarded headers:** the proxy adds `X-Forwarded-For` (the client's IP). A backend should trust that header only from its own proxy, since any client can send it.

## 4. What a WAF can and cannot filter

A **web application firewall (WAF)** is a reverse proxy that inspects HTTP requests at layer 7 against rules: signatures for SQL injection and cross-site scripting, rate limits, blocked paths. It can also apply a **virtual patch**: a rule that blocks one known exploit shape until you upgrade. [PR #45](./litellm-key-exposure.md)'s temporary fix is exactly that: drop form requests whose `Content-Type` is not the exact lowercase value.

| A WAF can | A WAF cannot |
| --- | --- |
| Drop requests matching a known bad pattern | Know your authorisation rules (whether this user may see ticket 42) |
| Rate-limit and block by IP or path | See traffic it does not sit in front of, such as calls between internal services |
| Normalise odd encodings before matching, if configured | Stop outbound requests your server decides to make (SSRF happens after the request is accepted) |
| Buy time while you patch | Fix a parser differential in general: it may parse the request a third way (see [note 20](./supply-chain-attacks-on-agents.md)) |

A misconfigured WAF or proxy that forwards to arbitrary hosts becomes an **open proxy**, one of the paths into cloud metadata that AWS designed IMDSv2 against.

## 5. HTTP redirects

A **redirect** is a 3xx response with a `Location` header naming another URL; clients that follow it make a second request there.

| Code | Meaning | Method on follow |
| --- | --- | --- |
| 301 / 302 | Moved permanently / found | GET stays GET; other methods may be changed to GET by some clients |
| 303 | See other | Always becomes GET |
| 307 / 308 | Temporary / permanent | Method and body kept |

Browsers follow redirects automatically. HTTP libraries differ: Python `requests` follows them by default for GET, `httpx` does not unless you set `follow_redirects=True`. The security point for [PR #41](./ssrf-in-mcp-servers.md): if you validate only the first URL and the library follows a redirect, the second request goes wherever the remote server says, including `http://127.0.0.1:...`. Turn redirects off and validate each hop yourself.

## Worked example

A VM with public IP `203.0.113.10` (a documentation address standing in for a real one) runs the [PR #39](../observability/self-hosted-langfuse.md) stack. Listing the listening sockets (`ss -tlnp`) should show:

| Local address | Process | Reachable from internet? |
| --- | --- | --- |
| `0.0.0.0:443` | caddy | Yes, intended |
| `127.0.0.1:3000` | langfuse-web | No |
| `127.0.0.1:8123`, `127.0.0.1:9000` | clickhouse | No |
| `127.0.0.1:9002` | minio | No |

A request to `https://traces.example.com/api/public/otel/v1/traces`: (1) DNS answers `203.0.113.10`; (2) the client opens TLS to port 443; (3) Caddy terminates TLS, adds `X-Forwarded-For`, and sends plain HTTP to `127.0.0.1:3000`; (4) Langfuse checks the API key. Now the mistake case: MinIO started with `-p 9002:9002` shows `0.0.0.0:9002`, so `curl http://203.0.113.10:9002` from a laptop answers and raw trace events are one leaked password away. [PR #39](../observability/self-hosted-langfuse.md)'s test "ports 3000 and 9002 did not answer from outside the host" is exactly this check, run from a second machine.

**Interview line:** "I bind every internal service to loopback or a private interface, put one TLS-terminating reverse proxy in front, and verify from outside that only 443 answers. A WAF buys time with virtual patches, but it cannot enforce my authorisation or stop my own server's outbound requests."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are the RFC 1918 private ranges? | `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` |
| What is `169.254.169.254`? | A link-local address where clouds serve instance metadata, including role credentials |
| Difference between binding to `127.0.0.1` and `0.0.0.0`? | Same host only vs every interface the machine has |
| What does TLS termination mean? | The proxy decrypts HTTPS and forwards plain HTTP to the backend |
| Why can a redirect defeat a URL check? | The library makes a second request to a URL you never validated |
| What can a WAF not do? | Know your authorisation rules or stop requests your server makes outward |

## Sources

- [RFC 1918: Address Allocation for Private Internets](https://www.rfc-editor.org/rfc/rfc1918), Rekhter et al., IETF
- [IPv4 Special-Purpose Address Space registry](https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml), IANA
- [Redirections in HTTP](https://developer.mozilla.org/docs/Web/HTTP/Guides/Redirections), MDN Web Docs
- [What is a WAF?](https://cloudflare.com/learning/security/web-application-firewall-waf), Cloudflare Learning Center

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
