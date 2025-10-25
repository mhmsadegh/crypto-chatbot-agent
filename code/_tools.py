import os
import json
import requests
import logging
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()




# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")




# OpenAI client for OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_KEY,
)

# Functions
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_crypto_price",
            "description": "Get live cryptocurrency price from Wallex.ir exchange. Use when user asks about price/قیمت/چند/چقدر",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Crypto symbol (BTC, ETH, SOL, USDT). Persian names: بیتکوین=BTC, اتریوم=ETH, سولانا=SOL, تتر=USDT"
                    },
                    "target": {
                        "type": "string",
                        "description": "Target currency. Default: TMN (Iranian Toman)"
                    }
                },
                "required": ["source", "target"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search web for crypto info, news, explanations. Use when user asks what/how/چیه/چطور or research questions",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query in English"
                    }
                },
                "required": ["query"]
            }
        }
    }
]




def get_crypto_price(source: str, target: str):
    """Get price from Wallex API"""
    symbol = f"{source}{target}"
    url = f"https://api.wallex.ir/v1/trades?symbol={symbol}"
    
    try:
        resp = requests.get(url, timeout=10)
        data = resp.json()
        
        if data.get("result", {}).get("latestTrades"):
            trade = data["result"]["latestTrades"][0]
            return {
                "success": True,
                "symbol": symbol,
                "price": trade["price"],
                "time": trade.get("timestamp", "")
            }
        return {"success": False, "error": "No data"}
    except Exception as e:
        return {"success": False, "error": str(e)}




def search_web(query: str):
    """Search using SerpAPI"""
    if not SERPAPI_KEY:
        return {"success": False, "error": "SerpAPI key not set"}
    
    try:
        resp = requests.get("https://serpapi.com/search", params={
            "q": query,
            "api_key": SERPAPI_KEY,
            "num": 3
        }, timeout=15)
        
        data = resp.json()
        results = [
            {
                "title": r["title"],
                "snippet": r["snippet"],
                "link": r["link"]
            }
            for r in data.get("organic_results", [])[:3]
        ]
        
        return {"success": True, "results": results}
    except Exception as e:
        return {"success": False, "error": str(e)}




def log_interaction(user_msg, func_name, func_args, result):
    """Log to JSON"""
    entry = {
        "time": datetime.now().isoformat(),
        "message": user_msg,
        "function": func_name,
        "args": func_args,
        "result": result
    }
    logger.info(json.dumps(entry, ensure_ascii=False))
    
    with open("logs.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")











# # Example usage ####################################################################



# user_msg = input("User message: ")

# response = client.chat.completions.create(
#     model=OPENROUTER_MODEL,
#     messages=[
#         {
#             "role": "system",
#             "content": "You're a crypto assistant. Use get_crypto_price for price queries. Use search_web for info/research. Persian crypto names: بیتکوین=BTC, اتریوم=ETH, سولانا=SOL, تتر=USDT"
#         },
#         {"role": "user", "content": user_msg}
#     ],
#     tools=tools,
#     tool_choice="auto"
# )



# msg = response.choices[0].message


# # Execute function
# tool_call = msg.tool_calls[0]
# func_name = tool_call.function.name
# func_args = json.loads(tool_call.function.arguments)

# logger.info(f"Function: {func_name}, Args: {func_args}")

# if func_name == "get_crypto_price":
#     result = get_crypto_price(func_args["source"], func_args["target"])
#     log_interaction(user_msg, func_name, func_args, result)
    
#     if result["success"]:
#         price = f"{float(result['price']):,.0f}"
#         print(
#             f"💰 **{func_args['source']}/{func_args['target']}**\n\n"
#             f"قیمت: `{price}` تومان\n"
#             f"منبع: Wallex.ir"
#         )
#     else:
#         print(f"❌ خطا: {result['error']}")

# elif func_name == "search_web":
#     result = search_web(func_args["query"])
#     log_interaction(user_msg, func_name, func_args, result)
    
#     if result["success"]:
#         text = f"🔍 **{func_args['query']}**\n\n"
#         for i, r in enumerate(result["results"], 1):
#             text += f"{i}. {r['title']}\n{r['snippet']}\n{r['link']}\n\n"
#         print(text)
#     else:
#         print(f"❌ خطا: {result['error']}")


