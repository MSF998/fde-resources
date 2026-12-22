# SSRF in MCP servers: when a fetch tool lends its network to an attacker

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Network basics for security](./network-basics-for-security.md), [SSRF and the confused deputy](./ssrf-and-confused-deputy.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Six MCP servers that fetched whatever address they were handed](https://www.cognivators.com/research/mcp-server-ssrf), Syed Anas Mohiuddin, Cognivators, 18 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [MCP: two transports](../tools-and-mcp/model-context-protocol/notes.md#two-transports), [MCP: a weather tool over a real API](../tools-and-mcp/model-context-protocol/building-servers.md#3-a-weather-tool-over-a-real-api), [Adversarial testing: defences](../evals/adversarial-testing.md#defences).

Many MCP tools fetch a URL: read a PDF, analyse a video, call an HTTP source. When the server runs inside a private network, any URL it fetches on someone else's behalf borrows its network position. That is server-side request forgery (SSRF, CWE-918), a "confused deputy" problem. The author found and reported six such bugs in six unrelated MCP servers, all now fixed. Four of the six already had validation; it failed because the check and the fetch did not line up.

## Three details that make MCP SSRF different

1. **The address often does not come from the model.** In one case a stranger registered a public catalog entry whose URL the server later fetched. Any data the model reads can carry the address.
2. **One check on the URL string is not enough.** A redirect can land on an internal host, and DNS can give one answer when you check and another when you connect.
3. **The response goes back to the model,** so the attacker can read what the server fetched.

Reachable targets: cloud metadata services, loopback, private internal services and internal ports.

## The six cases

| Product | CVE | Fixed in | What went wrong |
| --- | --- | --- | --- |
| Google MCP Toolbox for Databases | CVE-2026-14540 | 1.5.0 | Generic HTTP source had no redirect policy and no destination IP check, so an open redirect reached internal endpoints |
| JPMorgan Chase Documentation-Search MCP | CVE-2026-139902 | commit cc72482 | One tool had a domain allowlist; a sibling tool fetched similar URLs with no check |
| data.gouv.fr datagouv-mcp | CVE-2026-142159 | 1.0.0 | Fetched a URL from a catalog field anyone could register |
| mcp-video-analyzer | CVE-2026-138033 | 0.10.1 | Fetched any http(s) URL with a video file extension, following redirects |
| SylphxAI pdf-reader-mcp | CVE-2026-138030 | 3.2.0 (3.1.x), 3.0.15 (3.0.x) | Validated the resolved address, then a separate call resolved the name again: a check-then-use race (CWE-367) |
| Wazuh-MCP-Server | CVE-2026-138029 | commit 2bbfe12 | Validated the URL but never resolved the hostname, so a name pointing to loopback passed |

CVSS scores range from 2.3 (Low) to 8.0 (High); the Low ones reflect required user interaction and high attack complexity, not rarity. Two related cases outside the table: Agenta (CVE-2026-123786, fixed in 0.122.5), where a workspace member could set a URL that made the platform send a secret-resolve token to them, and PinePaper MCP (CVE-2026-137188, fixed in 1.6.22).

## The fixes the maintainers shipped

- **Google Toolbox:** a guard against DNS rebinding, plus operator-configurable allowed and blocked IP ranges.
- **JPMorgan:** both tools now go through one validator that rechecks every redirect.
- **data.gouv.fr:** validates the address actually connected to and rechecks each redirect.

## A defensive checklist for fetch tools

From the article:

| Control | What it means |
| --- | --- |
| Allowlist | Permit only the destinations this tool is meant to fetch |
| Scheme and credentials | Accept only `http` and `https`; reject URLs with embedded credentials |
| Resolve and check the address | Resolve the hostname and reject any non-global address (loopback, private, link-local, metadata) |
| Redirects | Turn off automatic redirects; validate every hop yourself, with a maximum hop count |
| DNS rebinding | Connect to the exact address you checked. A check followed by a normal fetch resolves the name twice and is still vulnerable. Use a transport that connects to the validated address, or a maintained SSRF-safe library |
| One validator | Every tool that fetches a URL uses the same validation path |
| Operator ranges | Let operators configure allowed and blocked IP ranges for their network |

```mermaid
flowchart TD
    U[URL from tool argument or data] --> S{Scheme http or https, no credentials, host on allowlist?}
    S -- no --> X[Reject]
    S -- yes --> R[Resolve hostname once]
    R --> A{Every address global, not in blocked ranges?}
    A -- no --> X
    A -- yes --> C[Connect to that checked address, redirects off]
    C --> H{Redirect?}
    H -- yes, under hop limit --> S
    H -- no --> OK[Return response]
```

### Sketch: the address check (added by me)

A minimal Python version of the "resolve and reject non-global" step, using only the standard library. It is not a full fix on its own: as the article stresses, the HTTP client must then connect to one of these exact addresses, not resolve the name again, and redirects must loop back through the same check.

```python
import ipaddress, socket
from urllib.parse import urlsplit

def checked_addresses(url: str, allowed_hosts: set[str]) -> list[str]:
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or parts.username or parts.password:
        raise ValueError("scheme or credentials not allowed")
    if parts.hostname not in allowed_hosts:
        raise ValueError("host not on allowlist")
    port = parts.port or (443 if parts.scheme == "https" else 80)
    infos = socket.getaddrinfo(parts.hostname, port)
    addrs = {info[4][0] for info in infos}
    if not addrs or any(not ipaddress.ip_address(a).is_global for a in addrs):
        raise ValueError("resolves to a non-global address")
    return sorted(addrs)  # connect to one of these, nothing else
```

## Testing tools the author built

- **mcp-safeguard `live`:** starts a server over stdio, probes its tools and confirms SSRF with a canary listener. It proved 2 of 7 lab vulnerabilities, so a clean run does not mean a server is safe, and it only covers what a stdio launch exposes.
- **mcp-safeguard `scan-source`:** statically flags check-then-fetch patterns. It gives some false HIGH findings; treat results as leads.
- A lab of seven vulnerable servers rebuilt from public CVEs.

**Limits:** six hand-found cases, not a measured rate across the MCP ecosystem.

## What this means for an FDE

1. **Treat every URL a tool fetches as attacker-controlled,** whether it comes from the model, a document or a catalog record. Indirect prompt injection makes this the normal case.
2. **Find the fetch paths when you audit a client's MCP servers.** List every tool that takes a URL or reads a URL from data, and check they share one validator.
3. **Check the order of operations,** not just the presence of a check: resolve once, check the IP, connect to that IP, recheck each redirect.
4. **Add network controls as a second layer.** Run MCP servers with egress limited to what they need and block cloud metadata endpoints at the network level, so a missed bug is not fatal (my addition, in the spirit of the operator ranges the Google fix added).
5. **Upgrade known servers.** If a client uses any of the six products, confirm they run at least the fixed version.

**Interview line:** "Any MCP tool that fetches a URL can be turned into SSRF, because the URL often comes from data the attacker controls. I use one allowlist-based validator, resolve once and connect to the checked address, recheck every redirect, and still limit the server's egress at the network layer."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is SSRF in an MCP server? | A tool fetches a URL on an attacker's behalf from inside a private network, reaching metadata services, loopback or internal services |
| Why is it worse with MCP? | The URL can come from any data the model reads, and the fetched response goes back to the model where the attacker can read it |
| Why did validated servers still fail? | The check and the fetch did not line up: no recheck on redirects, a second DNS lookup, or a hostname never resolved |
| What is the DNS rebinding fix? | Connect to the exact address you validated instead of resolving the name again |
| What about sibling tools? | Route every fetching tool through one shared validator |
| Does a clean scan mean safe? | No: the author's live probe proved 2 of 7 lab bugs; static scan output is leads |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the Python sketch of the address check, point 4 of the FDE section (network egress limits), the rest of the "What this means for an FDE" section, the interview line and the Q&A wording.

---

[AI engineering](../README.md) · [Home](../../README.md)
