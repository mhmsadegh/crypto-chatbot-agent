# Crypto Chatbot with LangChain + OpenRouter

A cryptocurrency chatbot that uses LangChain function calling with OpenRouter endpoint to handle price queries and research questions.

## Features

- 🪙 **Live Price Queries**: Fetch real-time cryptocurrency prices from Wallex.ir API
- 🔍 **Research Queries**: Perform web searches to answer questions about crypto projects
- 🤖 **Intelligent Routing**: Automatically decides whether to fetch prices or perform research
- 🌐 **Bilingual Support**: Handles both English and Persian queries
- 📝 **Comprehensive Logging**: Logs all queries and responses to JSON file

## Prerequisites

- Python 3.8+
- OpenRouter API key
- SerpAPI key (for web search)

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd crypto-chatbot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
export OPENROUTER_API_KEY="your_openrouter_api_key"
export SERPAPI_KEY="your_serpapi_key"
```

Or create a `.env` file:
```
OPENROUTER_API_KEY=your_openrouter_api_key
SERPAPI_KEY=your_serpapi_key
```

## API Keys Setup

### OpenRouter API Key
1. Sign up at https://openrouter.ai/
2. Go to Keys section
3. Create a new API key
4. Add credits to your account

### SerpAPI Key (Optional for web search)
1. Sign up at https://serpapi.com
2. Get your API key from dashboard
3. Free tier includes 100 searches/month

**Note**: The code includes mock mode for testing without SerpAPI key.

## Usage

### Basic Usage

```python
from crypto_agent import create_crypto_agent, process_query

# Initialize agent
agent = create_crypto_agent()

# Process a query
result = process_query("What's the price of BTC?", agent)
print(result['response'])
```

### Running Example Queries

```bash
python crypto_agent.py
```

This will run 6 example queries and save results to `query_logs.json`.

## Example Queries

### Price Queries
- English: "What's the price of BTC?"
- Persian: "قیمت سولانا چنده؟"
- With currency: "قیمت بیت کوین به دلار؟"

### Research Queries
- English: "What does Solana project do?"
- Persian: "پروژه اتریوم چیه؟"
- Technical: "Tell me about Cardano technology"

## Telegram Bot Integration

To integrate with Telegram, add this code:

```python
import telebot
from crypto_agent import create_crypto_agent, process_query

BOT_TOKEN = "your_telegram_bot_token"
bot = telebot.TeleBot(BOT_TOKEN)

# Initialize agent once
agent = create_crypto_agent()

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_query = message.text
    result = process_query(user_query, agent)
    
    if result["status"] == "success":
        bot.reply_to(message, result["response"])
    else:
        bot.reply_to(message, f"Error: {result.get('error', 'Unknown error')}")

# Start polling
bot.polling()
```

## Project Structure

```
crypto-chatbot/
├── crypto_agent.py          # Main agent implementation
├── telegram_bot.py          # Telegram bot integration (optional)
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── .env.example            # Environment variables template
├── query_logs.json         # Query logs (generated)
└── tests/
    └── test_agent.py       # Unit tests
```

## Logging

All queries are logged to `query_logs.json` with the following format:

```json
{
  "timestamp": "2025-01-15T10:30:00",
  "query": "What's the price of BTC?",
  "response": "💰 Price Information...",
  "status": "success"
}
```

## Supported Cryptocurrencies

The bot supports all cryptocurrencies available on Wallex.ir, including:
- BTC (Bitcoin)
- ETH (Ethereum)
- SOL (Solana)
- USDT (Tether)
- And many more...

## Special Persian Mappings

- "تتر" or "دلار تتر" → USDT
- "دلار" → USD
- "به پول ایران" → TMN (Iranian Toman)
- "به دلار" → USD

## Error Handling

The bot includes comprehensive error handling for:
- API connection failures
- Invalid cryptocurrency symbols
- Rate limiting
- Parsing errors

## Mock Mode

For testing without API keys, the bot includes mock mode:
- Price queries: Returns sample data structure
- Research queries: Returns mock response with setup instructions

## Troubleshooting

### "API key not found" error
- Ensure environment variables are set correctly
- Check `.env` file is in the correct directory

### "No results found" for price queries
- Verify the cryptocurrency symbol is correct
- Check Wallex.ir supports the requested pair

### Web search not working
- Verify SERPAPI_KEY is set
- Check you haven't exceeded API limits
- Use mock mode for testing

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review the troubleshooting section

## Acknowledgments

- Wallex.ir for cryptocurrency price data
- OpenRouter for LLM API access
- SerpAPI for web search capabilities
- LangChain for agent framework