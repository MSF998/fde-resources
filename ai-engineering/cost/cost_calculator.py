"""Cost calculator for LLM systems. No dependencies: run `python cost_calculator.py`.

Every price below was copied from the provider's own price list on 21 December 2026
(sources are in the notes in this folder). Prices change often: check the pricing page
and update PRICES before you quote a client.

The calculator works in the same steps as the notes:
1. count tokens per request (cached prefix, uncached input, output, thinking),
2. multiply by the price per million tokens (MTok),
3. multiply by volume, then add the non-token costs (embeddings, vector DB, compute).
"""

from dataclasses import dataclass

MTOK = 1_000_000
HOURS_PER_MONTH = 730  # AWS bills a month as 730 hours (365 x 24 / 12)


@dataclass
class Price:
    """USD per million tokens. cache_write is the 5-minute write price."""
    input: float
    output: float
    cache_write: float
    cache_read: float
    batch_discount: float = 0.5  # batch APIs charge half on Anthropic, OpenAI, Gemini, Bedrock


# Checked 21 December 2026. Anthropic: platform.claude.com/docs/en/about-claude/pricing.
# Bedrock global endpoints in us-east-1 match these; regional endpoints are 10 percent higher.
PRICES = {
    "claude-opus-5.5": Price(input=4.00, output=20.00, cache_write=5.00, cache_read=0.20),
    "claude-sonnet-5.5": Price(input=2.00, output=10.00, cache_write=2.50, cache_read=0.10),
    # Haiku 5.5 price for prompts up to 100,000 tokens (it costs 5x more above that)
    "claude-haiku-5.5": Price(input=0.10, output=0.50, cache_write=0.125, cache_read=0.01),
    # OpenAI caches automatically and does not charge extra for a write
    "gpt-6.2-sol": Price(input=2.00, output=10.00, cache_write=2.00, cache_read=0.10),
    "gpt-6-luna": Price(input=0.10, output=0.50, cache_write=0.10, cache_read=0.01),
}

EMBEDDING_PRICES = {  # USD per million tokens embedded
    "openai text-embedding-3-small": 0.02,
    "openai text-embedding-3-large": 0.13,
    "bedrock titan-text-embeddings-v2": 0.02,
    "bedrock cohere-embed-v4": 0.12,
    "gemini-embedding-2": 0.20,
}


def call_cost(p: Price, uncached_in=0, cache_read=0, cache_write=0, output=0, batch=False):
    """Cost of one model call in USD. Thinking tokens are billed as output: add them to output."""
    usd = (uncached_in * p.input + cache_read * p.cache_read
           + cache_write * p.cache_write + output * p.output) / MTOK
    return usd * (p.batch_discount if batch else 1.0)


def single_call(p: Price, prefix, variable_in, output, hit_rate=0.0, batch=False):
    """One call per request. prefix = stable tokens that can be cached (system prompt,
    instructions, examples, tool definitions). variable_in = what changes per request.
    hit_rate = share of calls that find the prefix already cached."""
    hit = call_cost(p, uncached_in=variable_in, cache_read=prefix, output=output, batch=batch)
    if hit_rate > 0:
        miss = call_cost(p, uncached_in=variable_in, cache_write=prefix, output=output, batch=batch)
    else:  # no caching at all: the prefix is ordinary input
        miss = call_cost(p, uncached_in=prefix + variable_in, output=output, batch=batch)
    return hit_rate * hit + (1 - hit_rate) * miss


def conversation(p: Price, system, chunks, question, answer, turns, cache_system=True):
    """A RAG chat. Every turn resends the system prompt and the history (old questions and
    answers), plus this turn's retrieved chunks. Old chunks are NOT kept in the history.
    Returns (usd for the whole conversation, total input tokens, total output tokens)."""
    usd = tin = tout = 0
    for k in range(1, turns + 1):
        history = (k - 1) * (question + answer)
        variable = chunks + question + history
        if cache_system:
            # assume the system prompt is warm (read) on every turn
            usd += call_cost(p, uncached_in=variable, cache_read=system, output=answer)
        else:
            usd += call_cost(p, uncached_in=system + variable, output=answer)
        tin += system + variable
        tout += answer
    return usd, tin, tout


def agent_loop(p: Price, prefix, task, steps, step_out, tool_result, final_answer,
               thinking_per_step=0, keep_thinking=False, cache=True):
    """An agent that makes `steps` tool calls, then writes a final answer.
    Call i resends prefix + task + everything earlier steps added (tool calls and results).
    With cache=True, each call reads everything the previous call sent from the cache and
    writes only the new tokens (incremental caching). Returns (usd, input, output)."""
    usd = tin = tout = 0
    added_per_step = step_out + tool_result + (thinking_per_step if keep_thinking else 0)
    calls = steps + 1  # the last call writes the final answer
    for i in range(calls):
        sent = prefix + task + i * added_per_step
        out = (final_answer if i == steps else step_out) + thinking_per_step
        if not cache:
            usd += call_cost(p, uncached_in=sent, output=out)
        elif i == 0:
            usd += call_cost(p, cache_write=sent, output=out)
        else:
            prev = prefix + task + (i - 1) * added_per_step
            usd += call_cost(p, cache_read=prev, cache_write=sent - prev, output=out)
        tin += sent
        tout += out
    return usd, tin, tout


def embedding_cost(tokens, price_per_mtok):
    return tokens * price_per_mtok / MTOK


def vector_bytes(n_vectors, dims, bytes_per_dim=4):
    """float32 vectors take 4 bytes per dimension, before metadata and index overhead."""
    return n_vectors * dims * bytes_per_dim


def break_even_tokens(gpu_cost_per_month, blended_api_price_per_mtok):
    """Monthly tokens at which a self-hosted GPU costs the same as the API."""
    return gpu_cost_per_month / blended_api_price_per_mtok * MTOK


def blended_price(p: Price, input_per_output):
    """Average USD per MTok for a workload that reads `input_per_output` input tokens
    for every output token (no caching)."""
    return (input_per_output * p.input + p.output) / (input_per_output + 1)


def money(x):
    if x >= 1:
        return f"${x:,.2f}"
    return f"${x:,.4f}" if x >= 0.01 else f"${x:,.6f}"


def example_ticket_triage():
    print("\n1. ServiceNow ticket triage: 2,000 tickets a day, 30 days")
    n = 2_000 * 30
    prefix, ticket, out = 2_500, 400, 150
    rows = [
        ("Sonnet 5.5, no caching", PRICES["claude-sonnet-5.5"], 0.0, False),
        ("Sonnet 5.5, cached prefix, 95% hits", PRICES["claude-sonnet-5.5"], 0.95, False),
        ("Haiku 5.5, no caching", PRICES["claude-haiku-5.5"], 0.0, False),
        ("Haiku 5.5, cached prefix, 95% hits", PRICES["claude-haiku-5.5"], 0.95, False),
    ]
    for name, p, hit, batch in rows:
        per = single_call(p, prefix, ticket, out, hit, batch)
        print(f"   {name:40s} per ticket {money(per)}  per month {money(per * n)}")
    backlog = single_call(PRICES["claude-sonnet-5.5"], prefix, ticket, out, 0.0, batch=True)
    print(f"   Backlog of 200,000 old tickets, Sonnet 5.5 batch, no caching: {money(backlog * 200_000)}")


def example_rag_chat():
    print("\n2. IT helpdesk RAG chatbot: 15,000 conversations a month, 3 turns each")
    convs = 15_000
    for name, key in (("Sonnet 5.5", "claude-sonnet-5.5"), ("Haiku 5.5", "claude-haiku-5.5")):
        usd, tin, tout = conversation(PRICES[key], system=1_200, chunks=2_000, question=50,
                                      answer=300, turns=3)
        print(f"   {name:10s} per conversation {money(usd)} ({tin:,} in, {tout:,} out)"
              f"  per month {money(usd * convs)}")
    q_tokens = convs * 3 * 50
    print(f"   Query embeddings ({q_tokens:,} tokens, text-embedding-3-small): "
          f"{money(embedding_cost(q_tokens, 0.02))} a month")


def example_agent():
    print("\n3. Ticket resolution agent: 300 tickets a day, 30 days, 6 tool calls each")
    n = 300 * 30
    args = dict(prefix=5_300, task=800, steps=6, step_out=150, tool_result=1_500, final_answer=400)
    for name, key, cache, think, keep in (
        ("Sonnet 5.5, no caching", "claude-sonnet-5.5", False, 0, False),
        ("Sonnet 5.5, incremental caching", "claude-sonnet-5.5", True, 0, False),
        ("Sonnet 5.5, caching, 1,000 thinking per call", "claude-sonnet-5.5", True, 1_000, False),
        ("Opus 5.5, caching, 1,000 thinking per call", "claude-opus-5.5", True, 1_000, False),
    ):
        usd, tin, tout = agent_loop(PRICES[key], cache=cache, thinking_per_step=think,
                                    keep_thinking=keep, **args)
        print(f"   {name:46s} per ticket {money(usd)} ({tin:,} in, {tout:,} out)"
              f"  per month {money(usd * n)}")


def example_embeddings():
    print("\n4. Knowledge base: 50,000 articles of about 1,500 tokens")
    corpus = 50_000 * 1_500
    chunk, overlap = 500, 50
    n_chunks = round(corpus / (chunk - overlap))
    embedded = n_chunks * chunk
    print(f"   {n_chunks:,} chunks, {embedded:,} tokens to embed")
    for name, price in EMBEDDING_PRICES.items():
        print(f"   {name:36s} one-off {money(embedding_cost(embedded, price))}")
    for dims in (1_024, 1_536, 3_072):
        gb = vector_bytes(n_chunks, dims) / 1e9
        print(f"   {dims:,} dimensions, float32: {gb:.2f} GB of raw vectors")


def example_self_host():
    print("\n5. Self-hosting break-even, one GPU running all month (us-east-1 on-demand)")
    gpus = {"g6.xlarge (1x L4, 24 GB)": 0.8048, "g5.xlarge (1x A10G, 24 GB)": 1.006,
            "g6e.xlarge (1x L40S, 48 GB)": 1.861, "p5.48xlarge / 8 (one H100)": 55.04 / 8}
    for name, hourly in gpus.items():
        monthly = hourly * HOURS_PER_MONTH
        line = f"   {name:30s} {money(monthly)} a month."
        for key in ("claude-haiku-5.5", "claude-sonnet-5.5"):
            bp = blended_price(PRICES[key], input_per_output=10)
            be = break_even_tokens(monthly, bp)
            line += f" vs {key} {be / MTOK:,.0f} MTok ({be / (HOURS_PER_MONTH * 3600):,.0f} tok/s)"
        print(line)


def example_aws_compute():
    print("\n6. Compute around the model (us-east-1)")
    fargate = 2 * (1 * 0.04048 + 2 * 0.004445) * HOURS_PER_MONTH
    print(f"   Fargate, 2 tasks of 1 vCPU and 2 GB, all month: {money(fargate)}")
    for label, n, secs, gb in (("triage", 60_000, 3, 0.5), ("agent", 9_000, 60, 1.0)):
        gbs = n * secs * gb
        usd = gbs * 0.0000166667 + n * 0.20 / MTOK
        print(f"   Lambda {label}: {n:,} runs x {secs} s x {gb} GB = {gbs:,.0f} GB-s -> {money(usd)}"
              " before the free tier")


def example_scenarios():
    print("\n7. Agent estimate as low / expected / high, and what moves it (Sonnet 5.5, cached)")
    p = PRICES["claude-sonnet-5.5"]
    fixed = dict(prefix=5_300, task=800, step_out=150, final_answer=400)
    scenarios = {  # tickets a day, tool calls, tokens per tool result, thinking per call
        "low": (200, 4, 1_000, 0),
        "expected": (300, 6, 1_500, 0),
        "high": (500, 10, 3_000, 1_500),
    }
    for name, (per_day, steps, result, think) in scenarios.items():
        usd, _, _ = agent_loop(p, steps=steps, tool_result=result, thinking_per_step=think, **fixed)
        print(f"   {name:9s} per ticket {money(usd)}  per month {money(usd * per_day * 30)}")
    base = dict(steps=6, tool_result=1_500, thinking_per_step=0, **fixed)

    def monthly(per_day=300, **change):
        args = dict(base)
        args.update(change)
        return agent_loop(p, **args)[0] * per_day * 30

    print(f"   sensitivity from expected ({money(monthly())}):")
    for label, value in (("10 tool calls", monthly(steps=10)),
                         ("3,000-token tool results", monthly(tool_result=3_000)),
                         ("1,500 thinking tokens per call", monthly(thinking_per_step=1_500)),
                         ("500 tickets a day", monthly(per_day=500))):
        print(f"     {label:32s} {money(value)}")


if __name__ == "__main__":
    print("Prices as of 21 December 2026. Check the pricing pages before quoting.")
    example_ticket_triage()
    example_rag_chat()
    example_agent()
    example_embeddings()
    example_self_host()
    example_aws_compute()
    example_scenarios()
