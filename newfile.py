
import logging
import sqlite3
from urllib.parse import quote_plus

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ========== SOZLAMALAR ==========

TOKEN = "9061226801:AAGxcjayUoVHfdftPdz4VSCNq1vjYDZnICU"

ADMIN_ID = 0  # O'z Telegram ID raqamingni yoz

logging.basicConfig(level=logging.INFO)

# ========== MENYU ==========

MENU = ReplyKeyboardMarkup(
    [
        ["🎬 Video qidirish", "🎵 Musiqa qidirish"],
        ["📥 Media yuborish", "ℹ️ Yordam"],
        ["🤖 Bot haqida"]
    ],
    resize_keyboard=True
)

# ========== BAZA ==========

def database():
    con = sqlite3.connect("universal_bot.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT
        )
    """)
    con.commit()
    con.close()


def add_user(user):
    con = sqlite3.connect("universal_bot.db")
    con.execute(
        "INSERT OR IGNORE INTO users VALUES (?, ?)",
        (user.id, user.username or "")
    )
    con.commit()
    con.close()


# ========== QIDIRUV ==========

def search_buttons(query, mode):
    q = quote_plus(query)

    if mode == "video":
        buttons = [
            [
                InlineKeyboardButton(
                    "▶️ YouTube",
                    url=f"https://www.youtube.com/results?search_query={q}"
                ),
                InlineKeyboardButton(
                    "🎵 TikTok",
                    url=f"https://www.tiktok.com/search?q={q}"
                )
            ],
            [
                InlineKeyboardButton(
                    "📸 Instagram",
                    url="https://www.instagram.com/explore/"
                ),
                InlineKeyboardButton(
                    "🔵 VK",
                    url=f"https://vk.com/video?q={q}"
                )
            ]
        ]

    else:
        buttons = [
            [
                InlineKeyboardButton(
                    "🎧 YouTube Music",
                    url=f"https://music.youtube.com/search?q={q}"
                ),
                InlineKeyboardButton(
                    "🎵 VK",
                    url=f"https://vk.com/audio?q={q}"
                )
            ],
            [
                InlineKeyboardButton(
                    "🎶 TikTok",
                    url=f"https://www.tiktok.com/search?q={q}"
                ),
                InlineKeyboardButton(
                    "📸 Instagram",
                    url="https://www.instagram.com/"
                )
            ]
        ]

    return InlineKeyboardMarkup(buttons)


# ========== START ==========

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    add_user(update.effective_user)

    context.user_data["mode"] = None

    await update.message.reply_text(
        "🤖 UNIVERSAL MEDIA BOT\n\n"
        "Assalomu alaykum!\n"
        "Botimizga xush kelibsiz!\n\n"
        "Kerakli xizmatni tanlang:",
        reply_markup=MENU
    )


# ========== YORDAM ==========

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 BOTDAN FOYDALANISH\n\n"
        "🎬 Video qidirish — video nomini yuboring.\n"
        "🎵 Musiqa qidirish — qo'shiq nomini yuboring.\n"
        "📥 Media yuborish — media fayl yuboring.\n\n"
        "Bot qidiruv havolalarini taqdim etadi."
    )


# ========== BOT HAQIDA ==========

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Universal Media Bot\n"
        "Versiya: 2.0\n"
        "Til: O'zbekcha\n"
        "Platformalar: YouTube, TikTok, Instagram, VK"
    )


# ========== MEDIA QABUL QILISH ==========

async def media_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ Media qabul qilindi!\n"
        "Qayta yuborilmoqda..."
    )

    await update.message.copy(
        chat_id=update.effective_chat.id
    )


# ========== ADMIN STATISTIKA ==========

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID or ADMIN_ID == 0:
        await update.message.reply_text("⛔ Ruxsat yo'q.")
        return

    con = sqlite3.connect("universal_bot.db")
    total = con.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]
    con.close()

    await update.message.reply_text(
        f"👨‍💻 ADMIN PANEL\n\n"
        f"👥 Foydalanuvchilar: {total}"
    )


# ========== MATN QABUL QILISH ==========

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "🎬 Video qidirish":
        context.user_data["mode"] = "video"
        await update.message.reply_text(
            "🔎 Video nomini yuboring:"
        )
        return

    if text == "🎵 Musiqa qidirish":
        context.user_data["mode"] = "music"
        await update.message.reply_text(
            "🎧 Qo'shiq yoki ijrochi nomini yuboring:"
        )
        return

    if text == "📥 Media yuborish":
        context.user_data["mode"] = None
        await update.message.reply_text(
            "O'zingizga tegishli yoki yuklashga "
            "ruxsatingiz bor media faylni yuboring."
        )
        return

    if text == "ℹ️ Yordam":
        await help_command(update, context)
        return

    if text == "🤖 Bot haqida":
        await about(update, context)
        return

    mode = context.user_data.get("mode")

    if mode in ("video", "music"):
        keyboard = search_buttons(text, mode)

        await update.message.reply_text(
            f"🔍 Qidiruv: {text}\n\n"
            "Platformani tanlang:",
            reply_markup=keyboard
        )
    else:
        await update.message.reply_text(
            "Avval menyudan xizmatni tanlang.",
            reply_markup=MENU
        )


# ========== XATOLIKLAR ==========

async def error_handler(update, context):
    logging.error("Xatolik: %s", context.error)


# ========== ISHGA TUSHIRISH ==========

def main():
    database()

    if TOKEN == "YANGI_TOKENNI_SHU_YERGA_QOY":
        print("Bot tokenini kiriting!")
        return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("stats", stats))

    app.add_handler(
        MessageHandler(
            filters.PHOTO |
            filters.VIDEO |
            filters.AUDIO |
            filters.VOICE |
            filters.Document.ALL,
            media_handler
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            text_handler
        )
    )

    app.add_error_handler(error_handler)

    print("UNIVERSAL MEDIA BOT ISHGA TUSHDI!")

    app.run_polling()


if __name__ == "__main__":
    main()
