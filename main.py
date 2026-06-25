from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

from database import (
    add_artist,
    remove_artist,
    get_artists,
    concert_exists,
    save_concert,
    clear_concerts,
    get_all_concerts,
    find_concerts_by_artist,
    clear_artists
)

from parser import find_concerts

TOKEN = "8976201511:AAHUmd2v7wO3oxfozhpVib3ESETFvjAgbds"
CHAT_ID = 1156781893


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Бот для отслеживания концертов готов!"
    )


async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):

    artist = " ".join(context.args)

    if artist == "":
        await update.message.reply_text(
            "Пример:\n/add Дима Билан"
        )
        return

    add_artist(artist)

    await update.message.reply_text(
        f"Добавил: {artist}"
    )


async def remove(update: Update, context: ContextTypes.DEFAULT_TYPE):

    artist = " ".join(context.args)

    remove_artist(artist)

    await update.message.reply_text(
        f"Удалил: {artist}"
    )


async def list_artists(update: Update, context: ContextTypes.DEFAULT_TYPE):

    artists = get_artists()

    if len(artists) == 0:
        text = "Список пуст"
    else:
        text = "\n".join(artists)

    await update.message.reply_text(text)


async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):

    artists = get_artists()

    if len(artists) == 0:
        await update.message.reply_text(
            "Список артистов пуст"
        )
        return

    concerts = find_concerts(artists)

    text = ""

    for concert in concerts:

        if not concert_exists(concert["url"]):

            save_concert(concert)

            text += (
                f"🎉 Новый концерт!\n\n"
                f"🎤 {concert['artist']}\n"
                f"📌 {concert['title']}\n"
                f"📍 {concert['place']}\n"
                f"📅 {concert['date']}\n\n"
                f"{concert['url']}\n\n"
            )

    if text == "":
        text = "Новых концертов не найдено"

    await update.message.reply_text(text)


async def all_concerts(update: Update, context: ContextTypes.DEFAULT_TYPE):

    concerts = get_all_concerts()

    if not concerts:
        await update.message.reply_text(
            "Концертов пока нет"
        )
        return

    text = "🎫 Найденные концерты:\n\n"

    for artist, title, date, place, url in concerts:

        text += (
            f"🎤 {artist}\n"
            f"📌 {title}\n"
            f"📍 {place}\n"
            f"📅 {date}\n"
            f"{url}\n\n"
        )

    await update.message.reply_text(text)


async def find(update: Update, context: ContextTypes.DEFAULT_TYPE):

    artist = " ".join(context.args)

    if artist == "":
        await update.message.reply_text(
            "Пример:\n/find Билан"
        )
        return

    concerts = find_concerts_by_artist(artist)

    if not concerts:
        await update.message.reply_text(
            "Ничего не найдено"
        )
        return

    text = ""

    for artist, title, date, place, url in concerts:

        text += (
            f"🎤 {artist}\n"
            f"📌 {title}\n"
            f"📍 {place}\n"
            f"📅 {date}\n"
            f"{url}\n\n"
        )

    await update.message.reply_text(text)


async def auto_check(context: ContextTypes.DEFAULT_TYPE):

    artists = get_artists()

    if len(artists) == 0:
        return

    concerts = find_concerts(artists)

    for concert in concerts:

        if not concert_exists(concert["url"]):

            save_concert(concert)

            text = (
                f"🎉 Новый концерт!\n\n"
                f"🎤 {concert['artist']}\n"
                f"📌 {concert['title']}\n"
                f"📍 {concert['place']}\n"
                f"📅 {concert['date']}\n\n"
                f"{concert['url']}"
            )

            await context.bot.send_message(
                chat_id=CHAT_ID,
                text=text
            )


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):

    clear_concerts()

    await update.message.reply_text(
        "🗑 Список найденных концертов очищен"
    )


async def clearartists(update: Update, context: ContextTypes.DEFAULT_TYPE):

    clear_artists()

    await update.message.reply_text(
        "🗑 Список артистов очищен"
    )


app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("add", add))
app.add_handler(CommandHandler("remove", remove))
app.add_handler(CommandHandler("list", list_artists))
app.add_handler(CommandHandler("check", check))
app.add_handler(CommandHandler("all", all_concerts))
app.add_handler(CommandHandler("find", find))
app.add_handler(CommandHandler("clear", clear))
app.add_handler(CommandHandler("clearartists", clearartists))

# Автоматическая проверка каждые 2 минуты
app.job_queue.run_repeating(
    auto_check,
    interval=120,
    first=5
)

print("Бот запущен")

app.run_polling()