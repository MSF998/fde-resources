# Models and messages

Why LangChain exists, what a message is, and how a chat remembers. Stage 1 of 5.

**You are here:** stage 1 of 5. Next: [Tool calling](./tool-calling.md).

```mermaid
flowchart LR
    A["1. A chatbot that breaks"] --> B["2. Five design questions"]
    B --> C["3. What LangChain adds"]
    C --> D["4. Messages"]
    D --> E["5. Keeping history"]
```

## Before you start

```bash
pip install -U langchain "langchain[openai]"   # Python 3.11 or later
```

Put your API key in an environment variable (`OPENAI_API_KEY`), never in the code or in notes.

## 1. A chatbot that breaks

The instructor's case is a travel-gear company with a lead-generation chatbot. It fails in four ways, and each failure is one missing piece.

| What the user saw | What is missing |
| --- | --- |
| It forgets the destination I just gave | The history is not sent. The model is stateless |
| It mixes me up with another user | History is not stored per user or conversation |
| It obeys "ignore your earlier instructions" | Nothing limits what a user message can make it do (prompt injection) |
| It answers about Thailand for a Japan request | Too much old context, or a bad summary of it |

**Interview line:** the model remembers nothing. Everything it "knows" about the chat is the list you send each time.

## 2. Five design questions

Ask these before building any AI app.

1. **Who is talking?** A user ID and a conversation ID.
2. **What should the model know right now?** Only what this turn needs.
3. **How is the information structured?** Roles and fields, not one blob of text.
4. **What do we remember?** Short-term (this conversation) or long-term (across conversations).
5. **What breaks when usage grows?** History length, cost, latency.

## 3. What LangChain adds

An **SDK** is a provider's own library for calling its API. Each one has a different request and response shape, so changing provider means rewriting code. LangChain puts one interface on top.

```python
from langchain.chat_models import init_chat_model

model = init_chat_model("openai:gpt-5.4-mini", temperature=0, timeout=30, max_retries=2)
reply = model.invoke("Suggest one thing to pack for Japan.")
print(reply.text)
```

- The string is `provider:model`. To change provider, change the string, install that provider's package and set its key.
- `invoke` returns an `AIMessage`. `.text` is a property, not a method.
- Model names change often. Check the provider's list before you copy one.

Provider classes such as `ChatOpenAI` still work. Use one when you need a setting only that provider has.

## 4. Messages

| Message | Who it is from |
| --- | --- |
| `SystemMessage` | You: the rules |
| `HumanMessage` | The user |
| `AIMessage` | The model |
| `ToolMessage` | Your code: the result of a tool (stage 2) |

**Never paste user text into the system prompt.** Keep rules in the system message and the user's words in a human message. This lowers the risk of prompt injection but does not remove it, so limit what the app can do as well.

## 5. Keeping history

The model is stateless, so you keep the list and send all of it.

```python
from langchain.messages import HumanMessage, SystemMessage

history = [SystemMessage("You are a travel assistant. Ask if a detail is missing.")]

def chat(text):
    history.append(HumanMessage(text))
    reply = model.invoke(history)
    history.append(reply)
    return reply.text
```

This works for one user in one process. History grows, so cap it or summarize it. Stage 4 replaces the list with a **checkpointer**, which stores history per conversation.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Why does the bot forget? | The model is stateless. Send the history each call |
| What does LangChain unify? | The call shape, messages and tool calls across providers |
| Is a system prompt a security control? | No. It helps, but limit actions in code |
| Short or long-term memory? | This conversation, or facts kept across conversations |

## Check yourself

1. Name the four chatbot failures and their causes.
2. Where should user text go, and why is that not enough on its own?

## Notes

- **Source:** FDE course technical session, 2026-06-30, and the recap in 2026-07-14.
- **Updated 2026-12-19:** `init_chat_model` replaces the per-provider call examples. `RunnableWithMessageHistory` and `MessagesPlaceholder` were removed, since the current docs keep chat memory with a checkpointer.
- **Corrected:** keeping system and user messages apart reduces prompt injection. It does not prevent it, as the session implied.
- **Docs:** [models](https://docs.langchain.com/oss/python/langchain/models), [messages](https://docs.langchain.com/oss/python/langchain/messages), [install](https://docs.langchain.com/oss/python/langchain/install).

**Next: [Stage 2: Tool calling](./tool-calling.md)** You can hold a conversation. Next the model gets to use your functions.

---

[LangChain](./README.md) · [Home](../../../README.md)
