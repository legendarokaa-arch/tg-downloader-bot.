import asyncio, os, re, logging, yt_dlp
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = "9231968994:AAGAD4Gt_OUA1Hr8VJSqjzBzZQsQKfv1K5c"
ADMIN_ID = 7116482204 # Твой ID
ADMIN_USERNAME = "PoliskyZAcBo" # Твой юз для связи

DOWNLOAD_DIR = "downloads"
if not os.path.exists(DOWNLOAD_DIR): os.makedirs(DOWNLOAD_DIR)

USERS_FILE = "users.txt" # Файл для хранения ID пользователей
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        pass

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Функция сохранения юзера
def save_user(user_id):
    with open(USERS_FILE, "r") as f:
        users = f.read().splitlines()
    if str(user_id) not in users:
        with open(USERS_FILE, "a") as f:
            f.write(f"{user_id}\n")

# Меню
main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="📥 Скачать"), KeyboardButton(text="🎁 Поддержать автора")],
    [KeyboardButton(text="🛠 Поддержка"), KeyboardButton(text="ℹ️ О боте")]
], resize_keyboard=True)

# Меню для админа (добавляется, если это админ)
admin_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="📥 Скачать"), KeyboardButton(text="🎁 Поддержать автора")],
    [KeyboardButton(text="🛠 Поддержка"), KeyboardButton(text="ℹ️ О боте")],
    [KeyboardButton(text="📊 Статистика (Админ)")]
], resize_keyboard=True)

WELCOME_IMAGE = "https://i.postimg.cc/tC1F1fV1/welcome.jpg" 

def is_url(text):
    return re.match(r'(https?://[^\s]+)', text)

def get_format_kb(url):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎬 Видео (MP4)", callback_data=f"video|{url}")],
        [InlineKeyboardButton(text="🎵 Аудио (MP3)", callback_data=f"audio|{url}")]
    ])

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    save_user(message.from_user.id) # Сохраняем пользователя
    
    caption = (
        "👋 **Привет! Я мультизагрузчик.**\n\n"
        "⚡️ **Без рекламы, без задержек, без подписок на каналы.**\n"
        "Всё чётко и быстро!\n\n"
        "Отправь мне ссылку с **YouTube, TikTok, Instagram, Twitter (X) или VK**, "
        "и я скачаю видео без водяных знаков или вытащу звук в MP3.\n\n"
        "⚠️ *Ограничение Telegram: файл до 50 МБ.*"
    )
    
    # Если это админ, показываем админ-меню
    kb = admin_kb if message.from_user.id == ADMIN_ID else main_kb
    
    try:
        await message.answer_photo(photo=WELCOME_IMAGE, caption=caption, parse_mode="Markdown", reply_markup=kb)
    except Exception:
        await message.answer(caption, parse_mode="Markdown", reply_markup=kb)

@dp.message(F.text == "📥 Скачать")
async def menu_download(message: types.Message):
    await message.answer("Просто отправь мне ссылку на видео или трек.", reply_markup=main_kb)

@dp.message(F.text == "🎁 Поддержать автора")
async def menu_support_author(message: types.Message):
    text = (
        "🎁 **Поддержать автора**\n\n"
        "Если тебе нравится бот и ты хочешь отблагодарить создателя, "
        "ты можешь отправить любой Telegram-подарок.\n\n"
        "Нажми на кнопку ниже, чтобы перейти в профиль автора и отправить подарок."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Перейти в профиль", url=f"https://t.me/{ADMIN_USERNAME}")]
    ])
    await message.answer(text, parse_mode="Markdown", reply_markup=kb)

@dp.message(F.text == "🛠 Поддержка")
async def menu_support(message: types.Message):
    text = (
        "🛠 **Техническая поддержка**\n\n"
        "Если вы столкнулись с какой-то проблемой, пожалуйста, обратитесь в техническую поддержку.\n\n"
        "Нажмите кнопку ниже, чтобы написать."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✍️ Написать в поддержку", url=f"https://t.me/{ADMIN_USERNAME}")]
    ])
    await message.answer(text, parse_mode="Markdown", reply_markup=kb)

@dp.message(F.text == "ℹ️ О боте")
async def menu_about(message: types.Message):
    text = (
        "ℹ️ **О боте**\n\n"
        "Этот бот создан для быстрого скачивания видео и музыки из популярных соцсетей.\n\n"
        "👨‍💻 **Создатель:** by Praton\n"
        "📌 **Версия:** 1.2\n"
        "⚡️ Без рекламы, без подписок."
    )
    await message.answer(text, parse_mode="Markdown")

# --- АДМИН-ПАНЕЛЬ ---
@dp.message(F.text == "📊 Статистика (Админ)")
async def admin_stats(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return # Если не админ, игнорируем
    
    with open(USERS_FILE, "r") as f:
        users = f.read().splitlines()
    
    text = (
        "📊 **Статистика бота**\n\n"
        f"👥 **Всего пользователей:** {len(users)} чел.\n"
        f"🤖 **Бот работает:** Стабильно\n"
        f"🔗 **Поддержка:** @{ADMIN_USERNAME}"
    )
    await message.answer(text, parse_mode="Markdown")

# --- ОБРАБОТКА ССЫЛОК ---
@dp.message(F.text)
async def handle_link(message: types.Message):
    url = message.text.strip()
    if not is_url(url):
        kb = admin_kb if message.from_user.id == ADMIN_ID else main_kb
        return await message.answer("❌ Это не похоже на ссылку. Отправь рабочую ссылку или используй меню ниже.", reply_markup=kb)
    
    await message.answer("⚙️ Ссылка получена. Выбери формат:", reply_markup=get_format_kb(url))

@dp.callback_query(F.data.startswith("video|") | F.data.startswith("audio|"))
async def process_download(call: types.CallbackQuery):
    await call.answer("Начинаю загрузку...")
    data = call.data.split("|", 1)
    mode, url = data[0], data[1]
    
    await call.message.edit_text(f"⏳ Скачиваю ({'видео' if mode=='video' else 'аудио'})... Это может занять время.")
    
    filepath = None
    try:
        ydl_opts = {
            'outtmpl': f'{DOWNLOAD_DIR}/%(title)s.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }
        
        if mode == 'audio':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            ydl_opts.update({'format': 'best[ext=mp4]/best'})

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            if mode == 'audio':
                filename = os.path.splitext(filename)[0] + '.mp3'
            
            if os.path.exists(filename):
                filepath = filename
            else:
                for f in os.listdir(DOWNLOAD_DIR):
                    if f.startswith(info['title']):
                        filepath = os.path.join(DOWNLOAD_DIR, f)
                        break

        if not filepath or not os.path.exists(filepath):
            return await call.message.edit_text("❌ Не удалось найти скачанный файл.")

        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        if size_mb > 50:
            os.remove(filepath)
            return await call.message.edit_text(f"❌ Файл слишком большой ({size_mb:.1f} МБ). Telegram принимает до 50 МБ.")

        await call.message.edit_text("📤 Отправляю файл...")
        if mode == 'audio':
            await call.message.answer_audio(types.FSInputFile(filepath))
        else:
            await call.message.answer_video(types.FSInputFile(filepath))

        os.remove(filepath)
        await call.message.delete()

    except Exception as e:
        await call.message.edit_text(f"❌ Ошибка: {str(e)[:100]}")
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

async def main():
    print("Бот-загрузчик запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
