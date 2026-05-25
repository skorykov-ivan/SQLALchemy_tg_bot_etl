from telebot import TeleBot
from sqlalchemy.orm import Session
from handlers.handler_commands import HandlerCommands
from handlers.handler_text import HandlerText, HandlerCallback


class HandlerMain:
    def __init__(self, bot: TeleBot, session: Session):
        self.commands = HandlerCommands(bot)
        self.text     = HandlerText(bot, session)
        self.callback = HandlerCallback(bot, session)

    def handle(self):
        # Порядок важен: сначала команды, потом текст, потом callback
        self.commands.handle()
        self.text.handle()
        self.callback.handle()
