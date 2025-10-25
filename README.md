**Crypto Chatbot Agent**

A Telegram bot that provides **live cryptocurrency prices** and **answers research questions about crypto projects** by performing web searches and synthesizing the results.

The bot uses an **LLM (OpenRouter/GPT-4o-mini)** to automatically decide whether a user message is a **price query** or a  **research question** , then executes the appropriate function.

---

## Features

1. **Live Crypto Prices**
   * Users can ask the bot about cryptocurrency prices in Persian or English.
   * Example:
     ```
     "قیمت بیتکوین چنده؟" or "What’s the price of BTC?"
     ```
   * The bot fetches the latest price from Wallex.ir and responds with:
     * Price (formatted)
     * Timestamp of the trade
     * Source (Wallex.ir)
2. **Crypto Project Research**
   * Users can ask the bot about crypto projects, coins, or general crypto concepts.
   * Example:
     ```
     "اتریوم چیه؟" or "What does Project X do?"
     ```
   * The bot performs a web search (via SerpAPI), retrieves the top results, and returns:
     * Titles, snippets, and links from the top results
     * Synthesized explanation grounded in sources
3. **Automatic Decision Making**
   * An **LLM** decides whether to:
     * Call the **Wallex price endpoint**
     * Or perform a **web search**
   * The bot executes the chosen function and logs each decision and its result.

---

## Inputs & Behavior

* **Input:** Telegram messages (via polling).
* **Decision:** Handled by LLM.
* **Output:** Messages with either the live price or synthesized web search results.
* **Logging:** All user messages, decisions, function calls, and results are logged in `logs.json`.

---

## Installation & Setup

1. **Create a virtual environment and activate it:**

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

3. **Set environment variables in a `.env` file:**

```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OPENROUTER_API_KEY=your_openrouter_api_key
SERPAPI_KEY=your_serpapi_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini
```

* `TELEGRAM_BOT_TOKEN`: Telegram bot token from BotFather.
* `OPENROUTER_API_KEY`: API key for OpenRouter (used for LLM decision-making).
* `SERPAPI_KEY`: API key for SerpAPI (web search).
* `OPENROUTER_MODEL`: LLM model for chatbot (default: `gpt-4o-mini`).

---

## Running the Bot

From the `src` directory:

```bash
python main.py
```

* The bot will initialize, test the Telegram connection, and start polling for messages.
* Supported command:
  * `/start`: Shows welcome message and instructions.

---

## Project Structure

```
.
├── README.md
├── requirements.txt
├── logs.json
├── src
│   ├── main.py        # Entry point, runs Telegram bot
│   ├── _bot.py        # Handles messages, LLM call, tool execution
│   └── _tools.py      # Tool implementations (Wallex API, SerpAPI, logging)
└── venv               # Virtual environment
```

---

## Example Queries

| Input                              | Type           | Example Response                       |
| ---------------------------------- | -------------- | -------------------------------------- |
| قیمت بیتکوین چنده؟ | Price Query    | 1,234,567 تومان (Wallex.ir)       |
| What’s the price of ETH?          | Price Query    | 45,678,900 تومان (Wallex.ir)      |
| اتریوم چیه؟              | Research Query | Top 3 web search results + explanation |
| سولانا چیست؟            | Research Query | Top 3 web search results + explanation |
| تتر چطوره؟                | Research Query | Top 3 web search results + explanation |
| What does Cardano do?              | Research Query | Top 3 web search results + explanation |

* All interactions are logged in `logs.json` with timestamp, user message, function called, arguments, and result.

---

## Notes

* **Mock mode:** If any API key is missing, the bot logs an error but continues running.
* **Persian and English support:** Both price queries and research queries are supported.
* **LLM-powered decision making:** The bot does not rely on keywords; the LLM determines which tool to use.

---

## Dependencies

* `python-telegram-bot>=20.0`
* `requests`
* `python-dotenv`
* `openai` (for OpenRouter client)
