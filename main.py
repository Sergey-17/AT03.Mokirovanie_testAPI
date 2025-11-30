import asyncio
import aiohttp
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Загружаем переменные окружения
load_dotenv()

# Получаем токен бота из .env
BOT_TOKEN = os.getenv('BOT_TOKEN')

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в .env файле")

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# URL API для получения афоризмов
API_URL = "http://api.forismatic.com/api/1.0/"


async def get_random_quote():
    """Получает случайный афоризм из API"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                API_URL,
                data={
                    'method': 'getQuote',
                    'format': 'json',
                    'lang': 'ru'
                }
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    quote_text = data.get('quoteText', 'Текст цитаты не найден')
                    quote_author = data.get('quoteAuthor', 'Автор неизвестен')
                    
                    if quote_author:
                        return f"💬 {quote_text}\n\n— {quote_author}"
                    else:
                        return f"💬 {quote_text}"
                else:
                    return f"❌ Ошибка API: статус {response.status}"
    except aiohttp.ClientError as e:
        return f"❌ Ошибка подключения к API: {str(e)}"
    except Exception as e:
        return f"❌ Произошла ошибка: {str(e)}"


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="API случайный афоризм", callback_data="get_quote")]
    ])
    
    await message.answer(
        "👋 Привет! Я бот для получения случайных афоризмов.\n\n"
        "Нажми на кнопку ниже, чтобы получить случайный афоризм:",
        reply_markup=keyboard
    )


@dp.callback_query(lambda c: c.data == "get_quote")
async def process_callback_get_quote(callback: types.CallbackQuery):
    """Обработчик нажатия на кнопку 'API случайный афоризм'"""
    try:
        # Отправляем уведомление о загрузке
        await callback.answer("Загружаю афоризм...")
        
        # Получаем афоризм
        quote = await get_random_quote()
        
        # Создаем клавиатуру для нового сообщения
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="API случайный афоризм", callback_data="get_quote")]
        ])
        
        # Отправляем результат с клавиатурой
        await callback.message.answer(quote, reply_markup=keyboard)
    except Exception as e:
        # Обрабатываем возможные ошибки
        await callback.answer(f"Ошибка: {str(e)}", show_alert=True)


async def main():
    """Главная функция для запуска бота"""
    print("Бот запущен...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nБот остановлен.")

