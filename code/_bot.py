import os
import json
import requests
import logging
from datetime import datetime
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
from _tools import tools, client, get_crypto_price, search_web, log_interaction
from _tools import *

load_dotenv()

os.environ["HTTP_PROXY"] = os.getenv("HTTP_PROXY")
os.environ["HTTPS_PROXY"] = os.getenv("HTTPS_PROXY")




async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 سلام!\n\n"
        "💰 قیمت ارزها: قیمت بیتکوین چنده؟\n"
        "🔍 اطلاعات: اتریوم چیه؟"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_msg = update.message.text
    await update.message.chat.send_action("typing")
    
    try:
        # Call LLM with function calling
        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You're a crypto assistant. Use get_crypto_price for price queries. Use search_web for info/research. Persian crypto names: بیتکوین=BTC, اتریوم=ETH, سولانا=SOL, تتر=USDT"
                },
                {"role": "user", "content": user_msg}
            ],
            tools=tools,
            tool_choice="auto"
        )
        
        msg = response.choices[0].message
        
        # No function call
        if not msg.tool_calls:
            await update.message.reply_text("متوجه نشدم. لطفا واضح‌تر بپرسید.")
            return
        
        # Execute function
        tool_call = msg.tool_calls[0]
        func_name = tool_call.function.name
        func_args = json.loads(tool_call.function.arguments)
        
        logger.info(f"Function: {func_name}, Args: {func_args}")
        
        if func_name == "get_crypto_price":
            result = get_crypto_price(func_args["source"], func_args["target"])
            log_interaction(user_msg, func_name, func_args, result)
            
            if result["success"]:
                price = f"{float(result['price']):,.0f}"
                await update.message.reply_text(
                    f"💰 **{func_args['source']}/{func_args['target']}**\n\n"
                    f"قیمت: `{price}` تومان\n"
                    f"منبع: Wallex.ir",
                    parse_mode="Markdown"
                )
            else:
                await update.message.reply_text(f"❌ خطا: {result['error']}")
        
        elif func_name == "search_web":
            result = search_web(func_args["query"])
            log_interaction(user_msg, func_name, func_args, result)
            
            if result["success"]:
                text = f"🔍 **{func_args['query']}**\n\n"
                for i, r in enumerate(result["results"], 1):
                    text += f"{i}. {r['title']}\n{r['snippet']}\n{r['link']}\n\n"
                await update.message.reply_text(text, parse_mode="Markdown")
            else:
                await update.message.reply_text(f"❌ خطا: {result['error']}")
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        await update.message.reply_text("❌ خطایی رخ داد")
