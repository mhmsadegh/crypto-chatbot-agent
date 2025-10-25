from langchain_openai import ChatOpenAI
from langchain_core.tools import Tool
from langchain.agents import initialize_agent
from langchain.agents.agent_types import AgentType

# --- LLM با OpenRouter ---
llm = ChatOpenAI(
    model_name="gpt-4o-mini",
    openai_api_base="https://openrouter.ai/api/v1",
    openai_api_key="sk-or-v1-...",  # کلیدت رو امن نگه دار
    temperature=0
)

# --- تعریف توول‌ها ---
def calculator_tool(inputs: dict):
    # انتظار داریم inputs = {"a": عدد1, "b": عدد2}
    a = inputs.get("a")
    b = inputs.get("b")
    if a is None or b is None:
        return "I need two numbers: a and b."
    return a + b

def weather_tool(inputs: dict):
    # انتظار داریم inputs = {"city": "CityName"}
    city = inputs.get("city")
    if not city:
        return "Please provide a city name."
    return f"Weather in {city} is sunny 25°C"

calculator = Tool(
    name="Calculator",
    func=calculator_tool,
    description="Calculates sum of two numbers. Provide input as {'a': number1, 'b': number2}"
)

weather = Tool(
    name="Weather",
    func=weather_tool,
    description="Provides weather info for a city. Provide input as {'city': 'CityName'}"
)

tools = [calculator, weather]

# --- Agent با LLM Function Calling ---
agent = initialize_agent(
    tools,
    llm,
    agent=AgentType.CHAT_CONVERSATIONAL_REACT_DESCRIPTION,
    verbose=True
)

# --- تست ---
print("Type 'exit' or 'quit' to stop.")
while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        break
    try:
        response = agent.run(user_input)
    except Exception as e:
        response = f"Error: {e}"
    print("Bot:", response)
