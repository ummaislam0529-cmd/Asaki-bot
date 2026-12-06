import os
from urllib.parse import quote

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ["BOT_TOKEN"]

# Ссылка на карточку в Яндекс Картах. Пока её нет, открывается поиск АСАКИ на картах.
REVIEW_URL = os.environ.get(
    "REVIEW_URL",
    "https://yandex.ru/maps/62/krasnoyarsk/?text=" + quote("Суши АСАКИ Космонавтов 17Г"),
)

SITE_URL = "https://sushi-asaki24.ru"

menu_keyboard = ReplyKeyboardMarkup(
    [
        ["🍱 Сеты", "🍣 Роллы"],
        ["🔥 Горячие роллы", "🧀 Запеченные роллы"],
        ["🥪 Сэндвичи", "🍙 Онигири"],
        ["🍤 Закуски", "🍜 Wok"],
        ["🍣 Суши", "🍥 Гунканы"],
        ["🥗 Салаты", "🥤 Напитки"],
        ["🍰 Десерты", "🥫 Соусы"],
        ["🔥 Акции", "⭐ Оставить отзыв"],
        ["📞 Контакты", "📲 WhatsApp"],
        ["💬 MAX"],
        [KeyboardButton("🍣 Открыть меню", web_app=WebAppInfo(url=SITE_URL))]
    ],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍣 Добро пожаловать в АСАКИ!\n\nВыберите раздел:",
        reply_markup=menu_keyboard
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    if text == "🔥 Акции":

        await update.message.reply_text(
            "🔥 АКЦИИ АСАКИ\n\n"
            "🎁 Самовывоз — скидка 10%\n"
            "(бонусы за самовывоз не начисляются)\n\n"
            "💰 Бонусы копятся за каждый заказ с доставкой\n\n"
            "🎂 День рождения:\n"
            "За 3 дня до и 3 дня после — ролл «Калифорния лайт» в подарок "
            "при заказе от 1200 ₽.\n"
            "Дата рождения должна быть указана в личном кабинете."
        )

    elif text == "⭐ Оставить отзыв":

        await update.message.reply_text(
            "⭐ Будем рады вашему отзыву:\n\n"
            f"{REVIEW_URL}"
        )

    elif text == "📞 Контакты":

        await update.message.reply_text(
            "📍 Красноярск\n"
            "ул. Космонавтов 17г\n\n"
            "📞 Телефон:\n"
            "+7 391 209-27-07\n\n"
            "🕐 Круглосуточно"
        )

    elif text == "📲 WhatsApp":

        await update.message.reply_text(
            "📲 WhatsApp:\n"
            "https://wa.me/79994462155"
        )

    elif text == "💬 MAX":

        await update.message.reply_text(
            "💬 MAX:\n"
            "Ссылка появится позже"
        )

    else:

        await update.message.reply_text(
            f"{text}\n\nНажмите «🍣 Открыть меню» для заказа."
        )

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Бот запущен...")

app.run_polling()
