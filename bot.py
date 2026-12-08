import asyncio
import json
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
    MenuButtonWebApp,
)

TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN")

if not WEBAPP_URL or not WEBAPP_URL.startswith("https://"):
    raise RuntimeError("WEBAPP_URL должен содержать HTTPS-адрес сайта")

bot = Bot(token=TOKEN)
dp = Dispatcher()

logging.basicConfig(level=logging.INFO)


@dp.message(CommandStart())
async def start(message: Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="✨ Открыть Lume",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ],
        resize_keyboard=True,
    )

    await message.answer(
        "✨ Добро пожаловать в Lume!\n\n"
        "Премиальная студия красоты в формате Telegram Mini App.\n\n"
        "Здесь вы можете посмотреть услуги, выбрать мастера "
        "и оформить демонстрационную запись.\n\n"
        "Нажмите кнопку ниже 👇",
        reply_markup=keyboard,
    )


@dp.message(F.web_app_data)
async def booking(message: Message):
    try:
        data = json.loads(message.web_app_data.data)

        if not isinstance(data, dict):
            raise ValueError("Некорректный формат")

        required = ("service", "price", "master", "date", "time")

        if not all(key in data for key in required):
            raise ValueError("Не хватает данных")

        service = str(data["service"])[:100]
        master = str(data["master"])[:60]
        date = str(data["date"])[:40]
        time = str(data["time"])[:20]

        price = data["price"]
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise ValueError("Некорректная цена")

        if price < 0 or price > 100000:
            raise ValueError("Цена вне допустимого диапазона")

        text = (
            "✨ ДЕМО-ЗАПИСЬ LUME\n\n"
            f"Услуга: {service}\n"
            f"Стоимость: {price:,.0f} ₽\n"
            f"Мастер: {master}\n"
            f"Дата: {date}\n"
            f"Время: {time}\n\n"
            "Это демонстрационная заявка. "
            "Реальное бронирование не выполнялось."
        )

        await message.answer(text)

        if ADMIN_ID:
            user = message.from_user
            username = (
                f"@{user.username}"
                if user and user.username
                else "без username"
            )
            await bot.send_message(
                ADMIN_ID,
                f"🔔 Новая демонстрационная заявка Lume\n"
                f"Клиент: {username}\n"
                f"Telegram ID: {user.id if user else 'неизвестен'}\n\n"
                f"{text}",
            )

    except (ValueError, TypeError, json.JSONDecodeError):
        await message.answer(
            "Не удалось обработать заявку. Попробуйте ещё раз."
        )
    except Exception:
        logging.exception("Ошибка обработки заявки")
        await message.answer("Произошла ошибка. Попробуйте позже.")


async def main():
    await bot.set_chat_menu_button(
        menu_button=MenuButtonWebApp(
            text="Открыть Lume",
            web_app=WebAppInfo(url=WEBAPP_URL),
        )
    )

    logging.info("Lume Demo Bot запускается")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
