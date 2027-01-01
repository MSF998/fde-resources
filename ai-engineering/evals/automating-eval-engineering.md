# Towards automating eval engineering

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every FDE portfolio project I build needs a real eval suite, and writing one from scratch is the step I'm most likely to skip. LangChain's Eval Engineering Skill has a coding agent (Claude Code or Codex) read the agent's repo and, optionally, its production traces, then interview me and build runnable, containerised eval tasks. That is the workflow I'd want for the discharge-note agent, the Islamic Q&A assistant and a client's ServiceNow resolution agent: the evals come from what the agent really does, I stay in charge of what gets tested, and costly or risky tools are simulated. It is also a clean interview answer to "how would you bootstrap evals for an agent that has none?"

**Source:** [Towards automating eval engineering](https://www.langchain.com/blog/towards-automating-eval-engineering), Vivek Trivedy, LangChain, 22 July 2026 (an older post, picked now). Read in full from a stored copy dated 31 December 2026. **The figure of the chat-langchain eval setup is an image and did not load.** The skill's repository ([langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills)) and [Harbor](https://github.com/harbor-framework/harbor) were not opened. Picked for the daily AI engineering reading list, 1 January 2027.

**Read first:** [grade the final state](./grade-the-final-state.md) (fake worlds and state-based verifiers), [evals FAQ](./evals-faq.md), [real-session evals](./real-session-evals.md) and [commontraces](./commontraces-agent-traces.md) (traces as eval material), [reinforcement learning and reward hacking](../foundations/reinforcement-learning-and-reward-hacking.md) (phase 8, useful background for the reward hacking list below)

*Question this note answers: how can a coding agent turn an agent's repo and traces into a runnable eval suite, and where does the human stay in the loop?*

## The argument

- Good evals come from the agent's own code and production traces, not a blank page.
- One-shot generation of evals gets much worse acceptance than an interactive process.
- The first verifier is rarely the final one: you run it, read the trajectories, and fix it.

## What the skill does

| Step | What happens |
| --- | --- |
| 1. Inspect the repo | Maps the agent's surface: prompts, models, tools, skills, hooks, and the data and services behind them (API calls) |
| 2. Mine traces (optional) | Reads traces pulled with tools like `langsmith-cli` to learn how tools behave in practice: arguments, results, errors. These observed contracts let it fake tools realistically |
| 3. Propose abilities to test | Suggests capabilities worth an eval |
| 4. Interview the user | You pick a direction, give feedback and approve each eval. You also decide which tools run live and which are simulated (costly calls, production writes) |
| 5. Build a Harbor task | Writes an executable, containerised task |

**Output layout:** one folder per task under `evals/<task-id>/`:

```
evals/<task-id>/
  task.toml          # task settings
  instruction.md     # what the agent is asked to do
  environment/       # Dockerfile that sets up tools and data
  tests/             # the verifier that scores the result
```

Because each task is a stable container, you can swap the model, prompt, tools or agent version and compare results directly, in parallel.

## Reading the verifier, not just the score

The post says to run each eval and read two trajectories: the **agent's** (messages, tool calls, actions) and the **verifier's** (evidence, reasoning, final score). That is how you catch reward hacking such as:

- citing irrelevant sources to get full credit,
- claiming actions the agent never took,
- using answer material that leaked into the environment,
- satisfying a proxy without doing the task.

## The case study

LangChain ran it on chat-langchain, its documentation Q&A agent. The environment held a documentation corpus behind search tools modelled on production. Tasks were real documentation questions taken from traces. The verifier checked answers against a golden answer and the cited documents.

**There are no numbers in the post:** no acceptance rates, no before and after scores. The claims (interviews improve acceptance, reading trajectories exposes reward hacking) are qualitative.

## What to be careful about

- Self-described and early: the authors say more automation is still to come.
- Quality depends on your answers in the interview and your domain knowledge.
- Simulated tools are only as good as the traces they were learned from. A tool behaviour never seen in traces won't be in the fake.
- Traces can hold customer data. On a client project, redact before a coding agent reads them.

## What this means for an FDE

- **For a ServiceNow ticket agent:** the repo scan finds the tools (KB search, CMDB lookup, update incident); traces show real arguments and errors; in the interview I'd mark "update incident" and "notify user" as simulated, and keep KB search live against a copy of the knowledge base. The verifier checks the final incident state, as in [grade the final state](./grade-the-final-state.md).
- **For my portfolio repos:** an `evals/` folder of Harbor-style tasks is visible proof of engineering discipline to a reviewer.
- **The loop to describe in interviews:** mine traces, find a failure, build an eval, improve the agent, re-run.

## Quick self-check

1. Why does the skill interview the user instead of generating all the evals in one go?
2. Which tools in an EricaAgent deployment would you simulate, and why?
3. Name two ways an agent could get full marks from a weak verifier, and how reading the verifier's trajectory would expose each.
4. What is in each of the four parts of a Harbor task folder?
