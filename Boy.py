from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, CallbackQueryHandler, filters

TOKEN = "8981865310:AAE2eHr9BLa5I3AUNYH-6Hktxfh8adipQ4Q"

OWNER_ID = None

afk = True
afk_text = "👋 Я сейчас занят, отвечу позже."

waiting_for_text = False

# ===== MENU =====
def panel():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤖 AFK ON/OFF", callback_data="afk")],
        [InlineKeyboardButton("✏️ Изменить автоответ", callback_data="edit")],
        [InlineKeyboardButton("📊 Статистика", callback_data="stats")]
    ])

# ===== START =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global OWNER_ID
    OWNER_ID = update.effective_user.id

    await update.message.reply_text(
        "🚀 BUSINESS BOT",
        reply_markup=panel()
    )

# ===== MESSAGES =====
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global afk, afk_text, OWNER_ID

    user = update.effective_user
    text = update.message.text or ""

    # уведомление тебе
    if OWNER_ID:
        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=f"📩 Новое сообщение\n👤 {user.full_name}\n💬 {text}"
        )

    # автоответ
    if afk:
        await update.message.reply_text(afk_text)

# ===== BUTTONS =====
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global afk, waiting_for_text

    q = update.callback_query
    await q.answer()

    if q.data == "afk":
        afk = not afk
        status = "ON 🟢" if afk else "OFF 🔴"

        await q.edit_message_text(
            f"🤖 AFK: {status}",
            reply_markup=panel()
        )

    elif q.data == "edit":
        waiting_for_text = True
        await q.edit_message_text("✏️ Напиши новый автоответ одним сообщением:")

    elif q.data == "stats":
        await q.edit_message_text("📊 Бот работает", reply_markup=panel())

# ===== TEXT INPUT =====
async def text_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global afk_text, waiting_for_text

    if not waiting_for_text:
        return

    afk_text = update.message.text
    waiting_for_text = False

    await update.message.reply_text(
        f"✅ Новый автоответ:\n{afk_text}",
        reply_markup=panel()
    )

# ===== APP =====
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
app.add_handler(MessageHandler(filters.TEXT, text_input))

print("🚀 BOT RUNNING")
app.run_polling()
