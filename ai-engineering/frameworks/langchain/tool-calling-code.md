# Tool calling: code

The session code for stage 2, lightly fixed (see Notes at the end).

**You are here:** stage 2 of 4, code. Before: [Tool calling](./tool-calling.md). Next: [Pydantic and structured output](./pydantic-and-structured-output.md).

**Source:** FDE course, technical session 09

**Date:** 2026-07-14 | **Track:** Technical | **Session:** 09

## Key Concepts

### Principles to remember while building any AI app

1. Who is talking (Session ID)
2. What should the your model see
3. Structure of the information
4. How much history should LLM see
5. What happens when we scale

### Tool Calling in Langchain

- Tool calling without langchain

```python
user_query = input("Enter your query: ")
prompt = f"""Imagine you're a helpful assistant, answer the user query-
I have a function 'weather_api' return the name of 'weather_api' only with no other text if the user asks a weather related question else answer normally
The function has no args, and returns the temperature in string format.
User query -
{user_query}"""
response = llm.invoke(prompt)
if(response.content == 'weather_api'):
  output = weather_api()
  new_query = user_query + response.content + f"Function output :{output}"
  response = llm.invoke(new_query)
  print(response.content)

else:
  response.content
```

- Langchain tool definition

```python
from langchain_core.tools import tool

@tool
def get_city_weather(city: str):
    """
    Fetches the current weather conditions for a specified city.

    Use this tool whenever a user asks about the weather, temperature,
    or humidity in a specific location.

    Args:
        city (str): The name of the city to check the weather for.
                    Examples: "Delhi", "Mumbai", "Bengaluru", "New York".

    Returns:
        dict: A dictionary containing the weather details with the following keys:
            - temperature (int): The current temperature in degrees Celsius.
            - humidity (int): The relative humidity percentage.
            - condition (str): A brief, readable description of the weather
                               (e.g., "Hot", "Humid", "Pleasant", "Unknown").
    """
    fake_weather_db = {
        "Delhi": {"temperature": 34, "humidity": 48, "condition": "Hot"},
        "Mumbai": {"temperature": 31, "humidity": 78, "condition": "Humid"},
        "Bengaluru": {"temperature": 27, "humidity": 60, "condition": "Pleasant"},
    }
    return fake_weather_db.get(
        city,
        {"temperature": 30, "humidity": 50, "condition": "Unknown"}
    )

# We call it using
get_city_weather.invoke({"city":"Delhi"})
# {'temperature': 34, 'humidity': 48, 'condition': 'Hot'}
```

- maintain tool instruction in the doc string of the function which will be appended to the llm's system prompt
- maintain a tool repo as dict. where the key is the tool name and value is the tool
  - ```python
      tool_repo = {'get_city_weather': get_city_weather, 'add_two_number': add_two_number}
    ```

- bind tools with llm object example

```python
sysmsg = "Imagine you're a helpful travel assistant, please answer the query carefully, call the tools if necessary, don't followup just answer"
from langchain.messages import HumanMessage, SystemMessage, ToolMessage

# Defining your LLM
llm = ChatOpenAI(
    model="gpt-5-mini"
)
#Tell your LLM about tools available. it holds	Schema/Description
llm_with_tools = llm.bind_tools([get_city_weather])
query = "What is the weather like in Delhi?"
messages_to_send = [sysmsg] + [HumanMessage(query)]
response = llm_with_tools.invoke(messages_to_send)

# Your code runs the tool, not the model
tool_repo = {get_city_weather.name: get_city_weather}
tool_details = response.tool_calls[0]
tool_name = tool_details["name"]
tool_message = tool_repo[tool_name].invoke(tool_details)
messages_to_send.append(response)
messages_to_send.append(tool_message)
llm.invoke(messages_to_send).content
```

- polished way of tool calling

```python
message_to_send = []
sysmsg = "IMagine you're a helpful travel assistant, please answer the query carefully, call the tools if necessary, don't followup just answer"
from langchain.messages import HumanMessage, SystemMessage, ToolMessage

# Defining your LLM
llm = ChatOpenAI(
    model="gpt-5-mini"
)
#Tell your LLM about tools available
llm_with_tools = llm.bind_tools([get_city_weather])

# Make your system prompt
system_message = SystemMessage(content = sysmsg)
# Make your user prompt
user_query = input("Please enter your message: ")
print()
user_message = HumanMessage(content = user_query)

# COmbine the messages
messages_to_send = [system_message, user_message]

response = llm_with_tools.invoke(messages_to_send)

# Append the AI message
messages_to_send.append(response)

if(response.tool_calls):
  # Get details of the first tool
  tool_details = response.tool_calls[0]
  # GEt the name of the tool to call
  tool_name = tool_details['name']
  # Calling that tool from repo with all tool details
  tool_output = tool_repo[tool_name].invoke(tool_details) # Output will be tool message

  messages_to_send.append(tool_output)
  response = llm_with_tools.invoke(messages_to_send)
  print(response.content)
else:
  print(response.content)
```

- langhcain structured tools and multiple tool calls.
- tools will be called paralelly

```python
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.messages import HumanMessage, SystemMessage, ToolMessage
  # This is already a LangChain tool
duckduckgo_search = DuckDuckGoSearchRun()
tools = [
    get_city_weather,
    duckduckgo_search
]

tool_repo = {
    tool.name: tool
    for tool in tools
}
# tool_repo output
# {'get_city_weather': StructuredTool(name='get_city_weather', description='Fetches the current weather conditions for a specified city.\n\nUse this tool whenever a user asks about the weather, temperature,\nor humidity in a specific location.\n\nArgs:\n    city (str): The name of the city to check the weather for.\n                Examples: "Delhi", "Mumbai", "Bengaluru", "New York".\n\nReturns:\n    dict: A dictionary containing the weather details with the following keys:\n        - temperature (int): The current temperature in degrees Celsius.\n        - humidity (int): The relative humidity percentage.\n        - condition (str): A brief, readable description of the weather\n                           (e.g., "Hot", "Humid", "Pleasant", "Unknown").', args_schema=<class 'langchain_core.utils.pydantic.get_city_weather'>, func=<function get_city_weather at 0x7aa1cef22700>),
#  'duckduckgo_search': DuckDuckGoSearchRun(api_wrapper=DuckDuckGoSearchAPIWrapper(region='wt-wt', safesearch='moderate', time='y', max_results=5, backend='auto', source='text'))}
message_to_send = []
sysmsg = "IMagine you're a helpful travel assistant, please answer the query carefully, call the tools if necessary, don't followup just answer"

# Defining your LLM
llm = ChatOpenAI(
    model="gpt-5-mini"
)
#Tell your LLM about tools available
llm_with_tools = llm.bind_tools([get_city_weather, duckduckgo_search])

# Make your system prompt
system_message = SystemMessage(content = sysmsg)
# Make your user prompt
user_query = input("Please enter your message: ")
print()
user_message = HumanMessage(content = user_query)

# COmbine the messages
messages_to_send = [system_message, user_message]

response = llm_with_tools.invoke(messages_to_send)

# Append the AI message
messages_to_send.append(response)

if response.tool_calls:
  # Run every tool the model asked for
  for tool_details in response.tool_calls:
    tool_name = tool_details['name']
    tool_output = tool_repo[tool_name].invoke(tool_details)  # a ToolMessage
    messages_to_send.append(tool_output)

  # Call the model once, after all the results are in
  response = llm_with_tools.invoke(messages_to_send)

print(response.content)
```

- if we want the llm to call tool in a specific sequence
- recieve the first tool call's response then based on that call the next tool

```python
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
sysmsg = """
Imagine you are a helpful travel assistant.

Answer the user's query carefully and call tools when necessary.

You have access to:
- get_city_weather: Use for weather information from the available database.
- duckduckgo_search: Use for recent information or web searches.
"""

llm = ChatOpenAI(
    model="gpt-5-mini"
)

llm_with_tools = llm.bind_tools(
    [get_city_weather, duckduckgo_search]
)

system_message = SystemMessage(content=sysmsg)

user_query = input("Please enter your message: ")
print()

user_message = HumanMessage(content=user_query)

messages_to_send = [
    system_message,
    user_message
]

response = llm_with_tools.invoke(messages_to_send)
while response.tool_calls:
    # Preserve the AIMessage containing all tool requests
    messages_to_send.append(response)
    # Execute every tool requested in this AIMessage
    for tool_call in response.tool_calls:
        tool_name = tool_call["name"]
        # Find the tool in the repository and execute it
        tool_output = tool_repo[tool_name].invoke(tool_call)
        messages_to_send.append(tool_output)
    response = llm_with_tools.invoke(messages_to_send)

# The loop ends when the model answers in text
messages_to_send.append(response)
print(response.content)
```

## Recent changes (December 2026)

- **LangChain 1.6 (Dec 10):** `ToolSearchMiddleware` (beta) lets an agent discover tools on demand instead of sending every tool schema up front. Useful when the tool list is large enough to bloat context.
- **LangChain 1.7 (Dec 15):** the agent v3 event streaming hooks are deprecated. The `transformers` parameter will be removed in 2.0.0, and `internal_call_metadata()` and `InternalCallTransformer` in 1.8.0.
- **LangGraph 1.3 (Dec 8):** needs Python 3.11 or later (3.10 support dropped).

Source: [LangChain changelog](https://docs.langchain.com/oss/python/releases/changelog)

## What I Built / Tried

-

## Insights & Opinions

-

## Questions / Gaps

-

## Links to Projects

-

## Notes

- **Corrected:** the first `bind_tools` example used `tool_repo` and `tool_name` before defining them. The multiple-calls example was not indented correctly and called the model inside the loop. The `while` example printed the answer twice.
- **Corrected:** "tools will be called in parallel" means the model asks for them in one reply. This `for` loop still runs them one after another.
- **Not verified:** none of this code was run when it was fixed.

**Next: [Stage 3: Pydantic and structured output](./pydantic-and-structured-output.md)** Tool arguments need a checked shape.

---

[LangChain](./README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
