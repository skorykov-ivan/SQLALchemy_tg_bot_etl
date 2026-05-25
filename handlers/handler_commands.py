from telebot import TeleBot
from markups.main import main_menu_markup


class HandlerCommands:
    def __init__(self, bot: TeleBot):
        self.bot = bot

    def handle(self):
        @self.bot.message_handler(commands=["start"])
        def cmd_start(message):
            self.bot.send_message(
                message.chat.id,
                "🐾 <b>Добро пожаловать в ветеринарную систему!</b>\n\n"
                "Выберите действие из меню ниже.",
                parse_mode="HTML",
                reply_markup=main_menu_markup(),
            )

        @self.bot.message_handler(commands=["help"])
        def cmd_help(message):
            text = (
                "📌 <b>Команды:</b>\n\n"
                "/start — главное меню\n"
                "/help  — эта справка\n\n"
                "<b>Кнопки меню:</b>\n"
                "🔍 Найти владельца — поиск по фамилии\n"
                "📝 Добавить владельца — новая запись\n"
                "📋 Список владельцев — пагинация + фильтр по букве\n"
                "🐾 Мои питомцы — питомцы конкретного хозяина\n"
                "💊 Услуги — каталог услуг\n"
                "📊 Аналитика — график посещений по месяцам"
            )
            self.bot.send_message(message.chat.id, text, parse_mode="HTML",
                                  reply_markup=main_menu_markup())
