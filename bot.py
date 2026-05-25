import os
from dotenv import load_dotenv
from telebot import TeleBot
from database.session import DBManager
from handlers.handler_main import HandlerMain

load_dotenv()

BOT_TOKEN    = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")

if __name__ == "__main__":
    db = DBManager(DATABASE_URL)
    bot = TeleBot(BOT_TOKEN, parse_mode=None)

    handler = HandlerMain(bot, db.session)
    handler.handle()

    print("Bot started. Polling...")
    bot.infinity_polling()
