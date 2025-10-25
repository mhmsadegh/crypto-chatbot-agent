from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import Tool
from langchain_core.messages import HumanMessage, ToolMessage
from llm_request import llm
from langchain_core.tools import tool


search = DuckDuckGoSearchRun()


@tool
def calculator(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b

search_tool = Tool(
    name="search",
    func=search.run,
    description="Search the web for information."
)

calc_tool = Tool(
    name="calculator",
    func=lambda x: calculator(**x),
    description="Add two numbers together. Input must be JSON like {'a': 2, 'b': 3}."
)

tools = [search_tool, calc_tool]

# LLM با هر دو tool
llm_with_tools = llm.bind_tools(tools)

messages = [
    ("system", "You are a helpful assistant."),
    ("human", "Calculate the sum of 23 and 19."),
]

ai_msg = llm_with_tools.invoke(messages)
messages.append(ai_msg)

for tool_call in ai_msg.tool_calls:
    tool_name = tool_call["name"].lower()
    if tool_name == "search":
        tool_output = search.run(tool_call["args"])
    elif tool_name == "calculator":
        tool_output = calculator.invoke(tool_call["args"])
    else:
        tool_output = "Unknown tool"

    messages.append(ToolMessage(tool_output, tool_call_id=tool_call["id"]))
print(messages)