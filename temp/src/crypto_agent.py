import os
import json
import requests
from datetime import datetime
from typing import Optional, Dict, Any
from langchain_openai import ChatOpenAI

from langchain_core.tools import Tool

# from langchain.agents import AgentExecutor, create_openai_functions_agent
# from langchain.agents.agent import AgentExecutor
from langchain_classic.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage
from langchain.tools import StructuredTool
from pydantic import BaseModel, Field

# ============================================================================
# 1. TOOL DEFINITIONS
# ============================================================================

class PriceInput(BaseModel):
    """Input schema for price lookup"""
    source: str = Field(description="Cryptocurrency symbol (e.g., BTC, ETH, SOL, USDT)")
    target: str = Field(default="TMN", description="Target currency (USD, TMN)")

class ResearchInput(BaseModel):
    """Input schema for research queries"""
    query: str = Field(description="Question about cryptocurrency project or technology")

def get_crypto_price(source: str, target: str = "TMN") -> str:
    """
    Fetch live cryptocurrency price from Wallex API using trades endpoint
    
    Args:
        source: Cryptocurrency symbol (BTC, ETH, SOL, etc.)
        target: Target currency (TMN, USDT, etc.)
    
    Returns:
        Formatted price information with timestamp
    """
    try:
        # Construct symbol pair (e.g., ETHTMN, BTCTMN)
        symbol = f"{source.upper()}{target.upper()}"
        
        # Wallex trades API endpoint
        url = f"https://api.wallex.ir/v1/trades"
        params = {"symbol": symbol}
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Check if we have results
        if 'result' not in data or 'latestTrades' not in data['result']:
            return f"❌ نتوانستم اطلاعات قیمت {source}/{target} را پیدا کنم. لطفاً نماد ارز را بررسی کنید."
        
        latest_trades = data['result']['latestTrades']
        
        if not latest_trades or len(latest_trades) == 0:
            return f"❌ هیچ معامله‌ای برای {source}/{target} یافت نشد."
        
        # Get the latest trade (first item)
        latest_trade = latest_trades[0]
        
        # Extract information
        price = float(latest_trade.get('price', 0))
        quantity = float(latest_trade.get('quantity', 0))
        trade_sum = float(latest_trade.get('sum', 0))
        is_buy = latest_trade.get('isBuyOrder', False)
        timestamp = latest_trade.get('timestamp', 'N/A')
        
        # Calculate average price from recent trades
        total_value = 0
        total_quantity = 0
        for trade in latest_trades[:10]:  # Use last 10 trades
            total_value += float(trade.get('sum', 0))
            total_quantity += float(trade.get('quantity', 0))
        
        avg_price = total_value / total_quantity if total_quantity > 0 else price
        
        # Format price with thousand separators
        def format_number(num):
            return "{:,.0f}".format(num)
        
        # Determine market trend
        if len(latest_trades) >= 2:
            first_price = float(latest_trades[0]['price'])
            last_price = float(latest_trades[-1]['price'])
            trend = "📈 صعودی" if first_price > last_price else "📉 نزولی" if first_price < last_price else "➡️ ثابت"
        else:
            trend = "➡️ ثابت"
        
        # Format timestamp
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            formatted_time = timestamp
        
        return f"""💰 اطلاعات قیمت {source}/{target}

قیمت آخرین معامله: {format_number(price)} {target}
قیمت میانگین (10 معامله): {format_number(avg_price)} {target}
حجم آخرین معامله: {quantity} {source}
نوع معامله: {"خرید 🟢" if is_buy else "فروش 🔴"}
روند بازار: {trend}

⏰ زمان آخرین معامله: {formatted_time}
📊 منبع: Wallex.ir"""
    
    except requests.RequestException as e:
        return f"❌ خطا در دریافت قیمت: {str(e)}\n\n💡 لطفاً اتصال اینترنت خود را بررسی کنید."
    except Exception as e:
        return f"❌ خطای غیرمنتظره: {str(e)}\n\n💡 ممکن است نماد ارز اشتباه باشد. نمادهای معتبر: BTC, ETH, SOL, USDT"

def research_crypto(query: str) -> str:
    """
    Research cryptocurrency using web search (SerpAPI)
    
    Args:
        query: User's research question
    
    Returns:
        Synthesized answer from search results
    """
    try:
        # Using SerpAPI for web search
        api_key = os.getenv("SERPAPI_KEY", "YOUR_SERPAPI_KEY")
        
        if api_key == "YOUR_SERPAPI_KEY":
            # Mock mode for testing
            return f"""🔍 نتیجه جستجو (حالت آزمایشی)

سوال: {query}

این یک پاسخ آزمایشی است. برای دریافت نتایج واقعی:
1. در https://serpapi.com ثبت‌نام کنید
2. کلید API خود را دریافت کنید  
3. آن را در متغیر محیطی SERPAPI_KEY قرار دهید

در حالت عادی، سیستم جستجوی وب انجام داده و پاسخ جامعی ارائه می‌دهد.

📚 اطلاعات کلی:
- برای سوالات مربوط به قیمت، از دستور "قیمت [نام ارز]" استفاده کنید
- برای اطلاعات تکنولوژیکی پروژه‌ها، سوال خود را مطرح کنید"""
        
        url = "https://serpapi.com/search"
        params = {
            "q": query,
            "api_key": api_key,
            "engine": "google",
            "num": 5,
            "gl": "ir",  # Set location to Iran
            "hl": "fa"   # Set language to Persian if possible
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        # Extract organic results
        organic_results = data.get("organic_results", [])
        
        if not organic_results:
            return "❌ نتیجه‌ای یافت نشد. لطفاً سوال خود را واضح‌تر بیان کنید."
        
        # Synthesize answer from top results
        synthesis = f"🔍 نتایج جستجو برای: {query}\n\n"
        
        for idx, result in enumerate(organic_results[:3], 1):
            title = result.get("title", "N/A")
            snippet = result.get("snippet", "N/A")
            link = result.get("link", "N/A")
            
            synthesis += f"📌 نتیجه {idx}: {title}\n"
            synthesis += f"{snippet}\n"
            synthesis += f"🔗 منبع: {link}\n\n"
        
        synthesis += f"⏰ زمان جستجو: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return synthesis
    
    except requests.RequestException as e:
        return f"❌ خطا در جستجو: {str(e)}\n\n💡 لطفاً اتصال اینترنت خود را بررسی کنید."
    except Exception as e:
        return f"❌ خطای غیرمنتظره: {str(e)}"

# ============================================================================
# 2. CREATE LANGCHAIN TOOLS
# ============================================================================

price_tool = StructuredTool.from_function(
    func=get_crypto_price,
    name="get_price",
    description="""دریافت قیمت لحظه‌ای ارزهای دیجیتال از صرافی Wallex. 
    این تابع را زمانی استفاده کن که کاربر در مورد قیمت، نرخ، یا ارزش یک ارز دیجیتال سوال می‌پرسد.
    مثال‌ها: "قیمت بیت کوین؟"، "اتریوم چنده؟"، "نرخ سولانا"
    """,
    args_schema=PriceInput
)

research_tool = StructuredTool.from_function(
    func=research_crypto,
    name="research_coin",
    description="""جستجوی وب و تحقیق درباره پروژه‌های ارز دیجیتال.
    این تابع را زمانی استفاده کن که کاربر در مورد تکنولوژی، تیم، یا اطلاعات کلی یک پروژه سوال می‌پرسد.
    مثال‌ها: "پروژه سولانا چیه؟"، "اتریوم چطور کار می‌کنه؟"، "تیم توسعه کاردانو"
    """,
    args_schema=ResearchInput
)

tools = [price_tool, research_tool]

# ============================================================================
# 3. SETUP LANGCHAIN AGENT WITH OPENROUTER
# ============================================================================

def create_crypto_agent():
    """
    Create LangChain agent with OpenRouter endpoint
    """
    
    # Initialize ChatOpenAI with OpenRouter
    llm = ChatOpenAI(
        model="openai/gpt-4o-mini",  # or any OpenRouter model
        openai_api_key=os.getenv("OPENROUTER_API_KEY", "YOUR_OPENROUTER_KEY"),
        openai_api_base="https://openrouter.ai/api/v1",
        temperature=0,
        model_kwargs={
            "headers": {
                "HTTP-Referer": "https://github.com/your-repo",  # Optional
                "X-Title": "Crypto Chatbot"  # Optional
            }
        }
    )
    
    # Create system prompt
    system_message = """تو یک دستیار هوشمند ارزهای دیجیتال هستی که به فارسی و انگلیسی صحبت می‌کنی.

توانایی‌های تو:
1. **پرس‌وجوی قیمت**: وقتی کاربر در مورد قیمت ارزهای دیجیتال سوال می‌پرسد (مثل "قیمت بیت کوین چنده؟"، "اتریوم چند تومن؟")، از تابع get_price استفاده کن.
2. **تحقیق و بررسی**: وقتی کاربر در مورد پروژه‌ها، تکنولوژی، یا اطلاعات کلی سوال می‌پرسد (مثل "پروژه سولانا چیه؟"، "اتریوم چطور کار می‌کنه؟")، از تابع research_coin استفاده کن.

قوانین مهم:
- برای "تتر" یا "دلار تتر" → symbol: USDT
- برای "دلار" → symbol: USD (اما معمولاً USDT در Wallex)
- برای "بیت کوین" → symbol: BTC
- برای "اتریوم" → symbol: ETH
- برای "سولانا" → symbol: SOL
- برای "به تومان"، "به پول ایران"، یا وقتی target مشخص نشده → target: TMN
- برای "به دلار"، "in USD" → target: USDT (چون USDT در Wallex استفاده می‌شود)

همیشه با کاربر مودب باش و پاسخ‌های واضح و دقیق بده.
اگر سوالی واضح نبود، برای روشن شدن سوال کن.

پاسخ‌هایت رو به همون زبانی که کاربر سوال کرده بده (فارسی یا انگلیسی)."""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])
    
    # Create agent
    agent = create_openai_functions_agent(llm, tools, prompt)
    
    # Create agent executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=3
    )
    
    return agent_executor

# ============================================================================
# 4. MAIN FUNCTION
# ============================================================================

def process_query(query: str, agent_executor: AgentExecutor) -> Dict[str, Any]:
    """
    Process a user query and return the result with logging
    
    Args:
        query: User's question
        agent_executor: LangChain agent executor
    
    Returns:
        Dictionary with query, response, and metadata
    """
    timestamp = datetime.now().isoformat()
    
    try:
        result = agent_executor.invoke({"input": query})
        
        log_entry = {
            "timestamp": timestamp,
            "query": query,
            "response": result.get("output", "بدون پاسخ"),
            "status": "success"
        }
        
        # Log to file
        with open("query_logs.json", "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        
        return log_entry
    
    except Exception as e:
        log_entry = {
            "timestamp": timestamp,
            "query": query,
            "error": str(e),
            "status": "error"
        }
        
        with open("query_logs.json", "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        
        return log_entry

# ============================================================================
# 5. EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Set your API keys as environment variables or replace here
    # os.environ["OPENROUTER_API_KEY"] = "your_key_here"
    # os.environ["SERPAPI_KEY"] = "your_key_here"
    
    print("🤖 در حال راه‌اندازی ربات ارزهای دیجیتال...")
    agent = create_crypto_agent()
    
    # Test queries - Persian and English
    test_queries = [
        "قیمت اتریوم چنده؟",
        "قیمت بیت کوین به تومان؟",
        "What's the price of SOL?",
        "قیمت سولانا چقدره؟",
        "پروژه اتریوم چیه؟",
        "Tell me about Bitcoin technology",
        "قیمت تتر چنده؟",
        "نرخ دلار به تومن؟"
    ]
    
    print("\n" + "="*60)
    print("تست ربات با سوالات نمونه")
    print("="*60 + "\n")
    
    for query in test_queries:
        print(f"\n📝 سوال: {query}")
        print("-" * 60)
        
        result = process_query(query, agent)
        
        if result["status"] == "success":
            print(f"✅ پاسخ:\n{result['response']}")
        else:
            print(f"❌ خطا: {result.get('error', 'خطای ناشناخته')}")
        
        print("\n" + "="*60)
    
    print("\n✅ تمام سوالات پردازش شد. لاگ‌ها را در 'query_logs.json' ببینید.")