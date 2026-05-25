from telebot import types

ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"


def main_menu_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton("🔍 Найти владельца"),
        types.KeyboardButton("📝 Добавить владельца"),
        types.KeyboardButton("📋 Список владельцев"),
        types.KeyboardButton("🐾 Мои питомцы"),
        types.KeyboardButton("💊 Услуги"),
        types.KeyboardButton("📊 Аналитика"),
    )
    return markup


def back_only_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("⬅️ Назад"))
    return markup


def go_home_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🏠 Главное меню"))
    return markup


def cancel_save_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(types.KeyboardButton("❌ Отмена"), types.KeyboardButton("💾 Сохранить"))
    return markup


def owners_list_markup(owners, page: int = 0,
                       letter: str | None = None) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=5)
    for o in owners:
        markup.add(types.InlineKeyboardButton(
            o.full_name, callback_data=f"owner_view__{o.id}"
        ))
    alpha_btns = []
    for ch in ALPHABET:
        label = f"✅{ch}" if ch == letter else ch
        alpha_btns.append(types.InlineKeyboardButton(
            label, callback_data=f"owner_alpha__{ch}"
        ))
    for i in range(0, len(alpha_btns), 5):
        markup.row(*alpha_btns[i:i + 5])
    nav = []
    if page > 0:
        nav.append(types.InlineKeyboardButton(
            "◀️ Назад", callback_data=f"owner_page__{letter or ''}_{page - 1}"
        ))
    if len(owners) == 10:
        nav.append(types.InlineKeyboardButton(
            "Вперёд ▶️", callback_data=f"owner_page__{letter or ''}_{page + 1}"
        ))
    if nav:
        markup.row(*nav)
    return markup


def owner_actions_markup(owner_id: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🐾 Питомцы", callback_data=f"owner_pets__{owner_id}"),
        types.InlineKeyboardButton("✏️ Изменить", callback_data=f"owner_edit__{owner_id}"),
        types.InlineKeyboardButton("🗑 Удалить",  callback_data=f"owner_del__{owner_id}"),
    )
    return markup


def pets_markup(pets, owner_id: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup()
    for p in pets:
        markup.add(types.InlineKeyboardButton(
            f"{p.name} ({p.species})", callback_data=f"pet_view__{p.id}"
        ))
    markup.add(types.InlineKeyboardButton(
        "➕ Добавить питомца", callback_data=f"pet_add__{owner_id}"
    ))
    return markup


def pet_actions_markup(pet_id: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("📋 Медкарта", callback_data=f"pet_med__{pet_id}"),
        types.InlineKeyboardButton("🗑 Удалить",  callback_data=f"pet_del__{pet_id}"),
    )
    return markup


def services_markup(services) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup()
    for s in services:
        markup.add(types.InlineKeyboardButton(
            f"{s.name} — {s.price} руб.", callback_data=f"svc_view__{s.id}"
        ))
    return markup
