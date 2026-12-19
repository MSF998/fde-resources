# LangChain core abstractions

Why LangChain exists, what a message is, and how a chatbot remembers. Stage 1 of 4.

**You are here:** stage 1 of 4. Next: [Tool calling](./tool-calling.md).

**Source:** FDE course technical session, 2026-06-30 (core abstractions), plus the recap quiz in 2026-07-14.

```mermaid
flowchart LR
    A["1. A chatbot that breaks"] --> B["2. Five design questions"]
    B --> C["3. API vs SDK vs LangChain"]
    C --> D["4. Messages and history"]
    D --> E["5. Prompts and session history"]
```

## 1. A chatbot that breaks

The instructor's case: "Vagabond.ai", a travel-gear company with a lead-generation chatbot. It fails in four ways. Each failure maps to one missing piece.

| What the user saw | What is missing |
| --- | --- |
| It forgets the destination I just gave | No conversation history is sent. The model is stateless |
| It mixes me up with another user | Storage is not keyed by user or session |
| It obeys "ignore your earlier instruction" | System, human and AI messages are not kept apart (prompt injection) |
| It answers Thailand for a Japan request | Too much old context shown, or a bad summary of it |

**Interview line:** the model remembers nothing. Everything it "knows" about the chat is the list you send it each time.

## 2. Five design questions

Ask these before building any AI app.

1. **Who is talking?** A session ID.
2. **What should the model know right now?** Only what this turn needs.
3. **How is the information structured?** Roles and fields, not one blob of text.
4. **What do we remember?** Short-term (this chat) versus long-term (across chats, via RAG, a knowledge graph or a cache).
5. **What breaks when usage grows?** History length, cost, latency.

## 3. API vs SDK vs LangChain

An **API** is a way to call a service over the network, for example `requests.get` returning JSON. Older APIs used SOAP and XML, modern ones use REST and JSON. An **SDK** is a library that wraps the API so you write less code.

The trouble: every provider's SDK looks different.

| Provider | Call shape (as taught) |
| --- | --- |
| Gemini (`google.genai`) | `client.models.generate_content(contents=..., config=types.GenerateContentConfig(system_instruction=...))` |
| OpenAI | `client.responses` with `input`, or the older `chat.completions.create` with a list of role messages |

Different request format, different response format, different place for the system prompt. **LangChain** gives one interface on top: `ChatGoogleGenerativeAI` or `ChatOpenAI`, both called with `.invoke(...)` and both returning an `AIMessage`. Switch provider by changing one line. OpenRouter is another way to reach many models behind one key (it charges a small extra, about 5 percent as quoted). LangChain itself adds no fee, only a few extra prompt tokens.

## 4. Messages and history

LangChain has message containers: `SystemMessage` (rules), `HumanMessage` (the user), `AIMessage` (the model's reply).

Two rules from the session:

- **Never put user text inside the system prompt.** The instructor's analogy: a joining letter versus a tax form. The rules live in one place and the user's words in another, so "ignore the above" is only user data, not a rule.
- **The model is stateless, so you keep the history.** After each call, append the human message and the AI reply to a list, and send the whole list next time. A loop with an exit word is the simplest chatbot.

History grows, so cap it (last N turns or a summary). Anything that must outlive the chat goes to long-term memory. Also teach the model to ask rather than assume when a detail is missing.

## 5. Prompts and session history

From the recap quiz in the next session (named, not demonstrated in the transcript):

| Piece | Job |
| --- | --- |
| `ChatPromptTemplate` | A reusable prompt with named slots |
| `MessagesPlaceholder` | Inserts a whole list of messages (the history) into the template |
| `RunnableWithMessageHistory` | Loads and saves history per session ID for you |

## Quick Q&A

| Question | Answer |
| --- | --- |
| Why does the bot forget? | The model is stateless. Send the history each call |
| Why not put user text in the system prompt? | It lets users overwrite your rules |
| What does LangChain unify? | The call shape and the response type across providers |
| Short vs long-term memory? | This chat's list versus RAG, a graph or a cache |

## Notes

- **Added by me:** the failure-to-cause table in section 1 and the Quick Q&A.
- **Not verified:** the exact Gemini and OpenAI method names are as spoken in class and SDKs change often, so check the current docs. The 5 percent OpenRouter figure is the instructor's.
- **Gap:** `MessagesPlaceholder` and `RunnableWithMessageHistory` appear only in a quiz recap, so there is no worked example here.

**Next: [Stage 2: Tool calling](./tool-calling.md)** You can now keep a conversation. Next the model gets to use your functions.

---

[LangChain](./README.md) · [Home](../../../README.md)
