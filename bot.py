from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = "8664653801:AAFMLxq8X0goc8j5LKi0ncAFgoEOrIukRhY"

afk = False
afk_text = "Я сейчас отошёл, отвечу позже."
messages_count = 0
waiting_for_text = False

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤖 AFK", callback_data="afk")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="settings")],
        [InlineKeyboardButton("📊 Статистика", callback_data="stats")]
    ])

def settings_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✏️ Автоответ", callback_data="edit")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 БОТ ЗАПУЩЕН", reply_markup=menu())

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global afk, messages_count, waiting_for_text, afk_text

    messages_count += 1

    if waiting_for_text:
        afk_text = update.message.text
        waiting_for_text = False
        await update.message.reply_text("✅ Автоответ обновлён")
        return

    if afk:
        await update.message.reply_text(afk_text)

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global afk, waiting_for_text

    q = update.callback_query
    await q.answer()

    if q.data == "afk":
        afk = not afk
        await q.edit_message_text(f"AFK: {afk}", reply_markup=menu())

    elif q.data == "settings":
        waiting_for_text = True
        await q.edit_message_text("✏️ Напиши новый автоответ")

    elif q.data == "stats":
        await q.edit_message_text(f"📊 Сообщений: {messages_count}", reply_markup=menu())

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
app.add_handler(CallbackQueryHandler(buttons))

app.run_polling()
