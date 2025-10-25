import os
import json
import requests
import logging
from datetime import datetime
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
from _bot import start, handle_message
from _tools import tools, client



load_dotenv()


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")



os.environ["HTTP_PROXY"] = os.getenv("HTTP_PROXY")
os.environ["HTTPS_PROXY"] = os.getenv("HTTPS_PROXY")


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Bot started!")
    app.run_polling()

if __name__ == "__main__":
    main()