import os
import json
import requests
import logging
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# ---------------------------
# Logging configuration
# ---------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------
# Configuration / API keys
# ---------------------------
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")

# ---------------------------
# OpenAI client for OpenRouter
# ---------------------------
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_KEY,
)

# ---------------------------
# Function definitions metadata
# ---------------------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_crypto_price",
            "description": (
                "Get live cryptocurrency price from Wallex.ir exchange. "
                "Use when user asks about price/قیمت/چند/چقدر"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": (
                            "Crypto symbol (BTC, ETH, SOL, USDT). "
                            "Persian names: بیتکوین=BTC, اتریوم=ETH, سولانا=SOL, تتر=USDT"
                        )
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
            "description": (
                "Search web for crypto info, news, explanations. "
                "Use when user asks what/how/چیه/چطور or research questions"
            ),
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

# ---------------------------
# Function implementations
# ---------------------------

def get_crypto_price(source: str, target: str):
    """
    Fetch live cryptocurrency price from Wallex API.
    Returns a dictionary with success status, symbol, price, and timestamp.
    """
    symbol = f"{source}{target}"
    url = f"https://api.wallex.ir/v1/trades?symbol={symbol}"
    
    try:
        resp = requests.get(url, timeout=10)
        data = resp.json()
        
        trades = data.get("result", {}).get("latestTrades")
        if trades:
            trade = trades[0]
            return {
                "success": True,
                "symbol": symbol,
                "price": trade["price"],
                "time": trade.get("timestamp", "")
            }
        return {"success": False, "error": "No trade data available"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_web(query: str):
    """
    Perform a web search using SerpAPI.
    Returns top 3 results with title, snippet, and link.
    """
    if not SERPAPI_KEY:
        return {"success": False, "error": "SerpAPI key not set"}
    
    try:
        resp = requests.get(
            "https://serpapi.com/search",
            params={"q": query, "api_key": SERPAPI_KEY, "num": 3},
            timeout=15
        )
        data = resp.json()
        results = [
            {"title": r["title"], "snippet": r["snippet"], "link": r["link"]}
            for r in data.get("organic_results", [])[:3]
        ]
        return {"success": True, "results": results}
    except Exception as e:
        return {"success": False, "error": str(e)}


def log_interaction(user_msg: str, func_name: str, func_args: dict, result: dict):
    """
    Log user interactions to both console and a JSON file.
    Stores timestamp, user message, function called, arguments, and result.
    """
    entry = {
        "time": datetime.now().isoformat(),
        "message": user_msg,
        "function": func_name,
        "args": func_args,
        "result": result
    }
    
    # Log to console
    logger.info(json.dumps(entry, ensure_ascii=False))
    
    # Append to logs.json
    with open("logs.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
