from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, FSInputFile
import asyncio
import json
import os
import sys
import logging

# Настройка логирования для отладки
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "***"
bot = Bot(token=TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

# Словарь для хранения выбора языка и истории навигации пользователя
user_data = {}

# Получаем путь к директории исполняемого файла
def get_base_path():
    if getattr(sys, 'frozen', False):  # Если запущено как .exe
        return os.path.dirname(sys.executable)
    else:  # Если запущено как .py
        return os.path.dirname(os.path.abspath(__file__))

BASE_PATH = get_base_path()

# Загружаем вопросы-ответы из файла
def load_data():
    json_path = os.path.join(BASE_PATH, "questions.json")
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Файл questions.json не найден по пути: {json_path}")
        raise
    except json.JSONDecodeError:
        logger.error(f"Ошибка в формате файла questions.json")
        raise

try:
    data = load_data()
except Exception as e:
    logger.error(f"Не удалось загрузить данные: {e}")
    exit(1)

# Главное меню выбора языка
lang_buttons = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🇰🇿 Қазақша"), KeyboardButton(text="🇷🇺 Русский")]
    ],
    resize_keyboard=True
)

@router.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Выберите язык / Тілді таңдаңыз:", reply_markup=lang_buttons)

# Обработчик выбора языка
@router.message(lambda message: message.text in ["🇰🇿 Қазақша", "🇷🇺 Русский"])
async def select_language(message: types.Message):
    lang = "kk" if "Қазақша" in message.text else "ru"
    user_data[message.from_user.id] = {"lang": lang, "history": ["main"]}
    markup = create_menu(lang, "main")
    await message.answer(data[lang]["main"]["text"], reply_markup=markup)

# Функция создания меню
def create_menu(lang, section):
    buttons = [[KeyboardButton(text=item)] for item in data[lang][section]["buttons"]]
    if section != "main":
        buttons.append([KeyboardButton(text="🔙 Назад"), KeyboardButton(text="🏠 В начало")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

# Обработчик кнопок
@router.message()
async def menu_handler(message: types.Message):
    user_id = message.from_user.id
    user_info = user_data.get(user_id, {"lang": "ru", "history": ["main"]})
    lang = user_info["lang"]
    history = user_info["history"]

    if message.text == "🏠 В начало":
        user_info["history"] = ["main"]
        await message.answer(data[lang]["main"]["text"], reply_markup=create_menu(lang, "main"))
        return

    if message.text == "🔙 Назад":
        if len(history) > 1:
            history.pop()
            prev_section = history[-1]
            await message.answer(data[lang][prev_section]["text"], reply_markup=create_menu(lang, prev_section))
        else:
            await message.answer("Вы уже в главном меню.", reply_markup=create_menu(lang, "main"))
        return

    if message.text in data[lang]:
        content = data[lang][message.text]
        history.append(message.text)

        if "file" in content:
            file_path = os.path.join(BASE_PATH, content["file"])
            if os.path.exists(file_path):
                await message.answer_document(FSInputFile(file_path))
            else:
                logger.warning(f"Файл не найден: {file_path}")
                await message.answer("Файл не найден.")

        await message.answer(content["text"], reply_markup=create_menu(lang, message.text))
    else:
        await message.answer("Неизвестная команда.")

async def main():
    logger.info("Бот запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())