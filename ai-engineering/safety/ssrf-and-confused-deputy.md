# SSRF and the confused deputy: when your server's network position does an attacker's errand

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Not checked against a source:** the 1988 date of Hardy's paper, and the description of the 2019 SSRF breach come from general knowledge, not from the sources below. Confirm before quoting them.

**Needed for:** [PR #41](./ssrf-in-mcp-servers.md) (SSRF in MCP servers), [PR #42](./mcp-oauth-across-clients.md) (MCP OAuth across clients), [PR #44](./layered-agent-security.md) (layered agent security), [PR #47](./agent-privilege-escalation.md) (agent privilege escalation)
**Read first:** [Network basics for security](./network-basics-for-security.md), [IAM roles](../../cloud/aws-solutions-architect-associate/04-iam-and-aws-cli.md#iam-roles)

*Question this note answers: why can "fetch this URL" leak cloud credentials, why did servers that validated URLs still fail, and what does a correct defence look like?*

## 1. The confused deputy and ambient authority

The term comes from Norm Hardy's 1988 paper. A compiler had permission to write files in its own home directory, so it could update a statistics file. A user asked it to write debugging output to `(SYSX)BILL`, the billing file in that same directory. The compiler used its own permission to obey, and the billing data was destroyed. The compiler was a **deputy** acting for the user, and it was **confused** about whose authority each action should use.

**Ambient authority** is permission a program has because of who or where it is (its account, its home directory, its network position), not because the request carried it. Ambient authority is what confused deputies misuse. Hardy's fix was **capabilities**: each request carries exactly the authority it needs, so the deputy cannot borrow its own.

Agent-era deputies from the PRs:

| Deputy | Its ambient authority | Who confuses it |
| --- | --- | --- |
| MCP fetch tool ([PR #41](./ssrf-in-mcp-servers.md)) | Its place inside a private network | Any data the model reads that contains a URL |
| AI gateway ([PR #45](./litellm-key-exposure.md)) | Provider API keys it attaches to outbound calls | A caller who changes where the call goes |
| Coding agent ([PR #47](./agent-privilege-escalation.md)) | The developer's shell, files and logged-in cloud CLI | The agent's own judgement after a tool said no |
| Agent with agent-only identity ([PR #44](./layered-agent-security.md), layer 5) | Its broad service account | A low-privilege user asking it for something |

## 2. SSRF

**Server-side request forgery (SSRF, CWE-918)** is the network version: the attacker supplies a URL and the server fetches it from where it sits. The attacker can reach things they cannot reach directly: loopback services, private-range databases and admin panels, internal ports, and the cloud metadata service. When the response comes back to the attacker it is **full-read SSRF**; when it does not it is **blind SSRF** (still useful for port scanning or triggering actions). MCP makes the full-read case normal, because the tool result goes back to the model and from there to whoever steers it.

## 3. The cloud metadata service

Every cloud VM can ask a link-local address, `169.254.169.254`, about itself: instance ID, region, and, if an **IAM role** is attached, **temporary credentials** for that role (access key, secret, session token). That is how a server gets AWS permissions without a stored key, which the IAM notes recommend. It also means: anything that can make the VM send an HTTP request to that address can get the role's credentials.

| | IMDSv1 | IMDSv2 |
| --- | --- | --- |
| How to read | A plain `GET` from the instance | First a `PUT` to get a session token (header `X-aws-ec2-metadata-token-ttl-seconds`, up to 6 hours), then send the token in `X-aws-ec2-metadata-token` |
| SSRF that controls only the URL | Gets credentials | Fails: it cannot issue the `PUT` with the header |
| Open reverse proxy or WAF | Gets credentials | Token refused if `X-Forwarded-For` is present; most WAFs do not pass `PUT` |
| Request relayed off the box | Works | Token response has IP TTL (hop limit) 1, so it dies at the first router |

AWS added IMDSv2 in November 2019, the year a widely reported breach used SSRF through a misconfigured WAF to read IMDSv1 role credentials. Require IMDSv2 on every instance (`HttpTokens=required`) and keep the role's permissions narrow. Google Cloud and Azure require a special request header (`Metadata-Flavor: Google`, `Metadata: true`), which blocks URL-only SSRF in the same spirit.

## 4. Defences that work, and the order that matters

From the OWASP cheat sheet and [PR #41](./ssrf-in-mcp-servers.md)'s fixes:

1. **Allowlist destinations** when the tool has a known purpose. Compare the normalised host exactly; no substring or suffix tricks.
2. **Scheme and credentials:** only `http` and `https`, no `user:pass@` in the URL.
3. **Resolve, then check every address:** A and AAAA records, rejecting anything not global (loopback, private, link-local, metadata, shared, IPv4-mapped IPv6). Parse addresses with a library, because `127.0.0.1` can also be written as `2130706433`, in octal, or in hex.
4. **Connect to the address you checked** (DNS pinning), keeping the original hostname for the `Host` header, TLS SNI and certificate check.
5. **No automatic redirects.** Validate each hop through steps 1 to 4, with a hop limit.
6. **One validator** shared by every tool that fetches, including the CIMD fetcher in [PR #42](./mcp-oauth-across-clients.md).
7. **Network layer:** egress allowlists, a firewall rule blocking `169.254.169.254` for workloads that do not need it, IMDSv2, least-privilege roles. If the code check fails, these still hold.

## 5. DNS rebinding and TOCTOU

**TOCTOU** (time of check to time of use, CWE-367) is any bug where you check one thing and then use something that may have changed. With URLs the thing that changes is the DNS answer. In **DNS rebinding**, the attacker controls a domain's DNS server and sets a time-to-live of 0, so every lookup is fresh: the first answer is a harmless public IP (the check passes), the second answer is `127.0.0.1` (the fetch lands inside). [PR #41](./ssrf-in-mcp-servers.md)'s pdf-reader case was exactly this: it validated the resolved address, then the HTTP library resolved the name again. The fix is step 4: resolve once and connect to that address. The same trick works against local services through a victim's browser, which is why the MCP spec makes local HTTP servers validate the `Origin` header.

```mermaid
sequenceDiagram
    participant T as Fetch tool
    participant D as Attacker DNS (TTL 0)
    participant H as HTTP library
    T->>D: resolve evil.example
    D-->>T: 198.51.100.7 (public, check passes)
    T->>H: get("http://evil.example/")
    H->>D: resolve evil.example again
    D-->>H: 127.0.0.1
    H->>H: connects to loopback: the bug
```

## Worked example

An MCP server on an EC2 instance with role `docs-reader` exposes `fetch_url`. A shared document the agent summarises contains a link to `http://169.254.169.254/...`.

| Configuration | Outcome |
| --- | --- |
| No checks, IMDSv1 | Tool fetches it; role credentials appear in the tool result the model sees |
| Hostname allowlist only, redirects on | Attacker uses an allowed site with an open redirect to `169.254.169.254`; credentials leak |
| Resolve and check, but library resolves again | Rebinding domain passes the check, connects to `127.0.0.1:9000` (an internal admin port) |
| Resolve once, check, connect to that IP, redirects off | Blocked at step 3: link-local is not global |
| Code bug remains, but IMDSv2 required and egress firewall blocks `169.254.169.254` | Request fails at the network; damage limited to what the role could not do anyway |

Only the last two rows are safe, and the last one is why the network layer exists.

**Interview line:** "A URL-fetching tool is a confused deputy with my network position, so I treat every URL as attacker-controlled. I resolve once, reject non-global addresses, connect to the checked IP, validate each redirect, share one validator, and still require IMDSv2 and egress limits so one missed bug does not leak cloud credentials."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a confused deputy? | A program that misuses its own authority on behalf of someone who lacks it |
| What is ambient authority? | Permission that comes from who or where a program is, not from the request |
| Why is cloud metadata the prize? | It hands out temporary credentials for the instance's IAM role |
| How does IMDSv2 help? | Needs a `PUT` for a session token, rejects forwarded requests, hop limit 1 |
| What is DNS rebinding? | The name resolves to a safe IP at check time and an internal IP at fetch time |
| Why disable redirects? | Each hop is a new URL you have not validated |

## Sources

- [Server-Side Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html), OWASP
- [Add defense in depth against open firewalls, reverse proxies, and SSRF vulnerabilities with enhancements to the EC2 Instance Metadata Service](https://aws.amazon.com/blogs/security/defense-in-depth-open-firewalls-reverse-proxies-ssrf-vulnerabilities-ec2-instance-metadata-service/), Colm MacCárthaigh, AWS Security Blog
- [The Confused Deputy](https://css.csail.mit.edu/6.566/2011/readings/confused-deputy.html), Norm Hardy (course reading copy, MIT)
- [CWE-918: Server-Side Request Forgery](https://cwe.mitre.org/data/definitions/918.html), MITRE

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
