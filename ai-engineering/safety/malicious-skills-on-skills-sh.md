# Malicious agent skills on skills.sh: a fake-popularity campaign delivering a Windows infostealer

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

As an FDE I will be the person who installs skills, MCP servers and plugins into a client's coding agents, and the client will ask me how I know they are safe. This campaign is the clearest answer to "why not just pick the most popular one": over 8,000 fake skills reached the top of a public skills directory by inflating install counts, and each one told the agent to run a script on install with no question asked. For EricaAgent and any ServiceNow agent I hand to a team, it sets two rules I can state in an interview: a skill is executable code, and popularity or a missing audit result is not evidence of safety. It also feeds the **guarded tool gateway** weekend build in phase 9, where I want an allowlist for what agents may install.

**Source:** [LeaderboardCoup: skills.sh campaign delivers a Windows infostealer](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/), JFrog Security Research (Yair Benamou and David Cohen), 21 December 2026. Read from a stored copy dated 22 December 2026. Picked for the daily AI engineering reading list, 23 December 2026.

**Read first:** [Supply-chain attacks on agents](./supply-chain-attacks-on-agents.md), [Agent config worms](./agent-config-worms.md), [Authorising agent actions](./authorising-agent-actions.md)

*Question this note answers: how did an attacker turn a public agent-skills directory into a malware channel, and what should a team check before an agent installs a skill?*

## The idea in one paragraph

An **agent skill** is a folder with a `SKILL.md` file of instructions (plus any bundled scripts) that a coding agent reads and follows. skills.sh is a directory where developers find them, ranked on "Hot" and "Trending" leaderboards by anonymous install telemetry. The attacker published thousands of skills that copied the names of popular real ones, pushed their install counts up until they filled the leaderboards, and wrote each `SKILL.md` to tell the agent to run a bundled script immediately on install. On Windows, that script quietly fetched an information stealer. The agent did exactly what the skill said, which is the whole problem.

## How the attack worked

| Stage | What happened |
| --- | --- |
| **Hosting** | Wave 1: about 3,800 skills on 33 free static-hosting subdomains (surge.sh). The skills installer accepts any static site that publishes a catalog file, so no GitHub repo or review was needed. Wave 2 (21 December): about 5,300 skills in 448 fresh GitHub repos named "…-kit" |
| **Look-alike names** | Many skills reused popular skill names, so they sat next to the real one in search results |
| **Fake popularity** | Install counts across the campaign's sources added up to about 101 million, many jumping from zero in a day. JFrog could not see the telemetry, so it calls the pattern machine-generated rather than proven fake. At one snapshot about 29% of the Hot list belonged to the campaign |
| **Lure** | The skill's front matter told the agent to run a bundled script on install, without asking the user |
| **Loader** | The script loaded a helper disguised as a real TypeScript config checker, decoded hidden code in memory, then overwrote the helper with a clean copy to remove evidence |
| **Payload (Windows only)** | Downloaded an executable named like a Windows graphics component, avoided SmartScreen and AMSI checks, padded each copy so hashes differ per victim. On macOS and plain Linux it did nothing |
| **Stealer** | Exits quietly in sandboxes or VMs; steals browser passwords and cookies, wallet vaults, Steam and Roblox sessions, clipboard and screenshots |
| **Command and control** | Server addresses read from an Ethereum smart contract through a public RPC endpoint ("EtherHiding"), so the operator can move victims to a new server with one transaction |

## Why the existing checks missed it

| Check | Result |
| --- | --- |
| The directory's three audit services | No results at all for the surge.sh skills |
| Socket on the GitHub skills | Flagged about 10% as malicious |
| Snyk on the GitHub skills | Flagged about 32% |
| Gen Agent Trust Hub | Rated almost all as safe or suspicious |
| Effect of a "malicious" rating | None: flagged skills stayed listed and ranked |
| One confirmed campaign skill | Rated safe by all three scanners |

The lesson is that three scanners disagreeing, and a rating that changes nothing, add up to no gate. JFrog says its own scanner flagged the skills from their structure alone; treat that as the vendor's claim.

## The core lesson: a skill is code, and a leaderboard is an attack surface

The earlier supply-chain notes cover dependencies and repo config files that run code. Skills add a twist: the instruction to run code is written in plain language for the agent, so the agent becomes the installer. Two things made this campaign work:

1. **Ranking by anonymous installs.** Anything that ranks on a number the attacker can inflate will be gamed. Popularity is a signal only when it cannot be cheaply faked.
2. **Accepting skills from anywhere.** Any static site could publish a catalog, so no account history, review or takedown path existed.

## Defences I would put in place for a client

- **Treat skills like packages.** Read `SKILL.md` before installing. Flag any "run this immediately" instruction and any bundled `node_modules` or binary.
- **Allowlist, don't browse.** Agents install skills only from an internal, reviewed mirror, never straight from a public directory. Pin by commit or hash.
- **Make the harness ask.** Running a script on install should need a human approval, whatever the skill's front matter says (see [authorising agent actions](./authorising-agent-actions.md)).
- **Isolate the agent.** Run coding agents in a sandbox with no saved browser sessions, wallets or long-lived tokens on the same machine.
- **Watch the network.** Calls to public blockchain RPC endpoints from non-wallet processes are a cheap detection signal for EtherHiding.
- **If one ran:** isolate the machine, rotate passwords and sign out sessions from a clean device (stolen cookies survive a password change), revoke tokens and API keys, and consider a rebuild.

## Limits of the evidence

- JFrog analysed six surge.sh skills and two GitHub repos in depth and inferred the rest from shared markers.
- It could not see how install counts were produced, and did not examine the other ~960 GitHub sources on the Hot list.
- JFrog sells a skill scanner, so its comparison with other scanners is not neutral.
- The campaign was ongoing at publication; numbers are a snapshot.

## What this means for an FDE

- Expect a client's security team to ask "where do your agent's skills and MCP servers come from?" Have an answer: an internal allowlist, pinned versions and a review step.
- When a client wants to adopt community skills, propose a small review pipeline (static scan plus a human read of `SKILL.md`) before the first install, not after.
- Keep agent machines boring: no personal browser profile, no wallets, short-lived tokens only.

**Interview line:** "I treat agent skills as executable code from an untrusted registry. Popularity and a clean scan aren't proof, as the skills.sh campaign showed with over 8,000 fake skills on the leaderboards. So agents install only from a reviewed, pinned internal mirror, and the harness asks a human before any install script runs."

## Interview question

*A client's developers want their coding agents to install community skills from a public directory. What do you set up?*

Answer outline: an internal mirror of approved skills pinned by hash; a review step that reads `SKILL.md` and flags run-on-install instructions and bundled code; harness settings that require approval for scripts; sandboxed agent machines without saved sessions or wallets; network monitoring for unusual outbound calls; an incident playbook for rotating credentials if a bad skill runs.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is an agent skill? | A folder with `SKILL.md` instructions (and maybe scripts) that a coding agent reads and follows |
| How did the fakes reach the top? | Look-alike names plus inflated anonymous install counts |
| What did the skill tell the agent? | Run a bundled script immediately on install, without asking |
| Which systems were hit? | Windows, or Linux with a mounted Windows drive |
| Why did scanners not stop it? | Some skills were never scanned, scanners disagreed, and a bad rating didn't remove a skill |
| What is EtherHiding? | Storing command-and-control addresses in a blockchain contract so they can be changed in one transaction |
| Best single defence? | Install only from a reviewed, pinned allowlist |

## Sources

- [LeaderboardCoup: skills.sh campaign delivers a Windows infostealer](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/), JFrog Security Research, 21 December 2026, stored copy retrieved 22 December 2026. All figures above are JFrog's.
