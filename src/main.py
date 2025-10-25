import os
import logging
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from _bot import start, handle_message

load_dotenv()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def test_connection():
    """Test connection to Telegram"""
    try:
        from telegram import Bot
        bot = Bot(token=BOT_TOKEN)
        me = await bot.get_me()
        logger.info(f"✅ Bot connected: @{me.username}")
        return True
    except Exception as e:
        logger.error(f"❌ Connection failed: {e}")
        return False

async def run_bot():
    """Run the bot"""
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Bot started!")
    
    # Use async polling
    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        
        # Keep bot running
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Stopping bot...")

def main():
    # Test connection
    if not asyncio.run(test_connection()):
        logger.error("Cannot connect to Telegram. Check your network/token.")
        return
    
    # Run the bot
    asyncio.run(run_bot())

if __name__ == "__main__":
    main()
