"""Обработчики текстовых сообщений и callback-запросов."""

from __future__ import annotations
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from telebot import TeleBot, types
from sqlalchemy.orm import Session

import database.crud as crud
from markups.main import (
    main_menu_markup, back_only_markup, go_home_markup, cancel_save_markup,
    owners_list_markup, owner_actions_markup, pets_markup, pet_actions_markup,
    services_markup,
)

MONTH_NAMES = ["Янв", "Фев", "Мар", "Апр", "Май", "Июн",
               "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"]


class HandlerText:
    def __init__(self, bot: TeleBot, session: Session):
        self.bot = bot
        self.session = session
        self._state: dict[int, dict] = {}

    def handle(self):
        b = self.bot

        @b.message_handler(func=lambda m: m.text in ("🏠 Главное меню",))
        def go_home(message):
            self._state.pop(message.chat.id, None)
            b.send_message(message.chat.id, "Главное меню:", reply_markup=main_menu_markup())

        # ── СПИСОК ВЛАДЕЛЬЦЕВ ─────────────────────────────────────────────────
        @b.message_handler(func=lambda m: m.text == "📋 Список владельцев")
        def show_owners_list(message):
            self._state.pop(message.chat.id, None)
            owners = crud.list_owners(self.session, page=0)
            b.send_message(
                message.chat.id, "📋 <b>Список владельцев</b>:",
                parse_mode="HTML",
                reply_markup=owners_list_markup(owners, page=0),
            )
            b.send_message(message.chat.id, "Навигация:", reply_markup=go_home_markup())

        # ── ПОИСК ─────────────────────────────────────────────────────────────
        @b.message_handler(func=lambda m: m.text == "🔍 Найти владельца")
        def ask_search(message):
            self._state[message.chat.id] = {"step": "search"}
            b.send_message(message.chat.id, "Введите часть имени/фамилии:",
                           reply_markup=back_only_markup())

        @b.message_handler(func=lambda m:
                self._state.get(m.chat.id, {}).get("step") == "search")
        def do_search(message):
            if message.text == "⬅️ Назад":
                self._state.pop(message.chat.id, None)
                b.send_message(message.chat.id, "Отменено.", reply_markup=main_menu_markup())
                return
            owners = crud.search_owners(self.session, message.text.strip())
            self._state.pop(message.chat.id, None)
            if not owners:
                b.send_message(message.chat.id, "😕 Ничего не найдено.",
                               reply_markup=main_menu_markup())
                return
            b.send_message(message.chat.id, f"Найдено: {len(owners)}",
                           reply_markup=owners_list_markup(owners))
            b.send_message(message.chat.id, "Навигация:", reply_markup=go_home_markup())

        # ── ДОБАВИТЬ ВЛАДЕЛЬЦА ────────────────────────────────────────────────
        @b.message_handler(func=lambda m: m.text == "📝 Добавить владельца")
        def start_add_owner(message):
            self._state[message.chat.id] = {"step": "owner_name"}
            b.send_message(message.chat.id, "Введите ФИО владельца:",
                           reply_markup=back_only_markup())

        @b.message_handler(func=lambda m:
                self._state.get(m.chat.id, {}).get("step") == "owner_name")
        def get_owner_name(message):
            if message.text == "⬅️ Назад":
                self._state.pop(message.chat.id, None)
                b.send_message(message.chat.id, "Отменено.", reply_markup=main_menu_markup())
                return
            self._state[message.chat.id]["name"] = message.text.strip()
            self._state[message.chat.id]["step"] = "owner_phone"
            b.send_message(message.chat.id, "Введите телефон (цифры):",
                           reply_markup=back_only_markup())

        @b.message_handler(func=lambda m:
                self._state.get(m.chat.id, {}).get("step") == "owner_phone")
        def get_owner_phone(message):
            if message.text == "⬅️ Назад":
                self._state[message.chat.id]["step"] = "owner_name"
                b.send_message(message.chat.id, "Введите ФИО владельца:",
                               reply_markup=back_only_markup())
                return
            phone = message.text.strip().replace("+", "").replace("-", "").replace(" ", "")
            if not phone.isdigit():
                b.send_message(message.chat.id, "⚠️ Только цифры!",
                               reply_markup=back_only_markup())
                return
            self._state[message.chat.id]["phone"] = phone
            self._state[message.chat.id]["step"] = "owner_email"
            b.send_message(message.chat.id,
                           "Введите email (или 💾 Сохранить, чтобы пропустить):",
                           reply_markup=cancel_save_markup())

        @b.message_handler(func=lambda m:
                self._state.get(m.chat.id, {}).get("step") in ("owner_email", "owner_confirm"))
        def get_owner_email_or_confirm(message):
            state = self._state.get(message.chat.id, {})
            if message.text == "❌ Отмена":
                self._state.pop(message.chat.id, None)
                b.send_message(message.chat.id, "Отменено.", reply_markup=main_menu_markup())
                return
            if message.text == "💾 Сохранить":
                try:
                    crud.create_owner(
                        self.session,
                        full_name=state["name"],
                        phone=state["phone"],
                        email=state.get("email"),
                    )
                    b.send_message(message.chat.id, "✅ Владелец добавлен!",
                                   reply_markup=main_menu_markup())
                except Exception as e:
                    b.send_message(message.chat.id, f"❌ Ошибка: {e}",
                                   reply_markup=main_menu_markup())
                finally:
                    self._state.pop(message.chat.id, None)
                return
            if state["step"] == "owner_email":
                if "@" not in message.text:
                    b.send_message(message.chat.id, "⚠️ Некорректный email.",
                                   reply_markup=cancel_save_markup())
                    return
                state["email"] = message.text.strip()
                state["step"] = "owner_confirm"
                preview = (
                    f"Проверьте данные:\n\n"
                    f"👤 ФИО: {state['name']}\n"
                    f"📞 Тел: {state['phone']}\n"
                    f"📧 Email: {state.get('email', '—')}\n\n"
                    "Нажмите 💾 Сохранить для подтверждения."
                )
                b.send_message(message.chat.id, preview, reply_markup=cancel_save_markup())

        # ── УСЛУГИ ────────────────────────────────────────────────────────────
        @b.message_handler(func=lambda m: m.text == "💊 Услуги")
        def show_services(message):
            services = crud.list_services(self.session)
            if not services:
                b.send_message(message.chat.id, "Услуги не добавлены.",
                               reply_markup=main_menu_markup())
                return
            b.send_message(message.chat.id, "💊 <b>Каталог услуг:</b>",
                           parse_mode="HTML", reply_markup=services_markup(services))
            b.send_message(message.chat.id, "Навигация:", reply_markup=go_home_markup())

        # ── АНАЛИТИКА ─────────────────────────────────────────────────────────
        @b.message_handler(func=lambda m: m.text == "📊 Аналитика")
        def show_analytics(message):
            rows = crud.visits_by_month(self.session)
            if not rows:
                b.send_message(message.chat.id, "Нет данных за текущий год.",
                               reply_markup=main_menu_markup())
                return
            months = [MONTH_NAMES[int(r.month) - 1] for r in rows]
            counts = [r.cnt for r in rows]
            fig, ax = plt.subplots(figsize=(9, 4))
            ax.bar(months, counts, color="#4a90d9", edgecolor="white")
            ax.set_title("Посещения по месяцам", fontsize=14, pad=12)
            ax.set_xlabel("Месяц")
            ax.set_ylabel("Кол-во посещений")
            ax.grid(axis="y", alpha=0.4, linestyle="--")
            plt.tight_layout()
            buf = io.BytesIO()
            plt.savefig(buf, format="png", dpi=130)
            buf.seek(0)
            plt.close(fig)
            b.send_photo(message.chat.id, buf,
                         caption="📊 Статистика посещений за год",
                         reply_markup=main_menu_markup())

        # ── МОИ ПИТОМЦЫ ───────────────────────────────────────────────────────
        @b.message_handler(func=lambda m: m.text == "🐾 Мои питомцы")
        def ask_pets_owner(message):
            self._state[message.chat.id] = {"step": "search_pets"}
            b.send_message(message.chat.id, "Введите фамилию владельца:",
                           reply_markup=back_only_markup())

        @b.message_handler(func=lambda m:
                self._state.get(m.chat.id, {}).get("step") == "search_pets")
        def show_pets(message):
            if message.text == "⬅️ Назад":
                self._state.pop(message.chat.id, None)
                b.send_message(message.chat.id, "Отменено.", reply_markup=main_menu_markup())
                return
            owners = crud.search_owners(self.session, message.text.strip())
            self._state.pop(message.chat.id, None)
            if not owners:
                b.send_message(message.chat.id, "Владелец не найден.",
                               reply_markup=main_menu_markup())
                return
            owner = owners[0]
            pets = crud.get_pets_by_owner(self.session, owner.id)
            if not pets:
                b.send_message(message.chat.id,
                               f"У {owner.full_name} нет питомцев.",
                               reply_markup=main_menu_markup())
                return
            b.send_message(message.chat.id,
                           f"🐾 Питомцы: <b>{owner.full_name}</b>",
                           parse_mode="HTML",
                           reply_markup=pets_markup(pets, owner.id))
            b.send_message(message.chat.id, "Навигация:", reply_markup=go_home_markup())

        # ── Заглушка ──────────────────────────────────────────────────────────
        @b.message_handler(func=lambda m: True)
        def fallback(message):
            b.send_message(message.chat.id, "Используйте кнопки меню.",
                           reply_markup=main_menu_markup())


class HandlerCallback:
    """Обработчик inline-callback кнопок."""

    def __init__(self, bot: TeleBot, session: Session):
        self.bot = bot
        self.session = session

    def handle(self):
        b = self.bot

        @b.callback_query_handler(func=lambda c: True)
        def router(call: types.CallbackQuery):
            data = call.data
            cid = call.message.chat.id

            if data.startswith("owner_alpha__"):
                letter = data.split("__", 1)[1]
                owners = crud.list_owners(self.session, page=0, letter=letter)
                try:
                    b.edit_message_reply_markup(
                        cid, call.message.message_id,
                        reply_markup=owners_list_markup(owners, page=0, letter=letter),
                    )
                except Exception:
                    pass
                b.answer_callback_query(call.id)

            elif data.startswith("owner_page__"):
                raw = data.split("__", 1)[1]
                last_us = raw.rfind("_")
                letter = raw[:last_us] if last_us > 0 else None
                page = int(raw[last_us + 1:])
                owners = crud.list_owners(self.session, page=page, letter=letter)
                try:
                    b.edit_message_reply_markup(
                        cid, call.message.message_id,
                        reply_markup=owners_list_markup(owners, page=page, letter=letter),
                    )
                except Exception:
                    pass
                b.answer_callback_query(call.id)

            elif data.startswith("owner_view__"):
                oid = int(data.split("__")[1])
                owner = crud.get_owner_by_id(self.session, oid)
                if not owner:
                    b.answer_callback_query(call.id, "Не найдено")
                    return
                text = (
                    f"👤 <b>{owner.full_name}</b>\n"
                    f"📞 {owner.phone}\n"
                    f"📧 {owner.email or '—'}\n"
                    f"🐾 Питомцев: {len(owner.pets)}"
                )
                b.send_message(cid, text, parse_mode="HTML",
                               reply_markup=owner_actions_markup(oid))
                b.answer_callback_query(call.id)

            elif data.startswith("owner_pets__"):
                oid = int(data.split("__")[1])
                owner = crud.get_owner_by_id(self.session, oid)
                pets = crud.get_pets_by_owner(self.session, oid)
                if not pets:
                    b.send_message(cid, f"У {owner.full_name} нет питомцев.")
                else:
                    b.send_message(cid, f"🐾 Питомцы <b>{owner.full_name}</b>:",
                                   parse_mode="HTML",
                                   reply_markup=pets_markup(pets, oid))
                b.answer_callback_query(call.id)

            elif data.startswith("owner_del__"):
                oid = int(data.split("__")[1])
                ok = crud.delete_owner(self.session, oid)
                b.answer_callback_query(call.id, "Удалён" if ok else "Ошибка")
                b.send_message(cid, "✅ Владелец удалён." if ok else "❌ Ошибка.",
                               reply_markup=main_menu_markup())

            elif data.startswith("pet_view__"):
                pid = int(data.split("__")[1])
                pet = crud.get_pet_by_id(self.session, pid)
                if not pet:
                    b.answer_callback_query(call.id, "Не найдено")
                    return
                text = (
                    f"🐾 <b>{pet.name}</b>\n"
                    f"Вид: {pet.species}\n"
                    f"Порода: {pet.breed or '—'}\n"
                    f"Дата рождения: {pet.birth_date or '—'}\n"
                    f"Владелец: {pet.owner.full_name}"
                )
                b.send_message(cid, text, parse_mode="HTML",
                               reply_markup=pet_actions_markup(pid))
                b.answer_callback_query(call.id)

            elif data.startswith("pet_med__"):
                pid = int(data.split("__")[1])
                pet = crud.get_pet_by_id(self.session, pid)
                mc = pet.med_card if pet else None
                if not mc:
                    b.answer_callback_query(call.id, "Медкарта не найдена")
                    return
                text = (
                    f"📋 <b>Медкарта: {pet.name}</b>\n\n"
                    f"Диагноз: {mc.diagnosis or '—'}\n"
                    f"Аллергии: {mc.allergies or '—'}\n"
                    f"Последняя вакцинация: {mc.last_vaccine or '—'}\n"
                    f"Примечания: {mc.notes or '—'}"
                )
                b.send_message(cid, text, parse_mode="HTML")
                b.answer_callback_query(call.id)

            elif data.startswith("pet_del__"):
                pid = int(data.split("__")[1])
                ok = crud.delete_pet(self.session, pid)
                b.answer_callback_query(call.id, "Удалён" if ok else "Ошибка")
                b.send_message(cid, "✅ Питомец удалён." if ok else "❌ Ошибка.",
                               reply_markup=main_menu_markup())

            else:
                b.answer_callback_query(call.id)
