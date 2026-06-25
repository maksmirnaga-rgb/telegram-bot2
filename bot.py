import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, CallbackQueryHandler, filters

TOKEN = "8981865310:AAE2eHr9BLa5I3AUNYH-6Hktxfh8adipQ4Q"

# ================= DB =================
conn = sqlite3.connect("crm.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT,
    text TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
)
""")

conn.commit()

# ================= STATE =================
ADMIN_ID = None
reply_to_user = None

# ================= HELPERS =================
def set_val(k,v):
    cursor.execute("REPLACE INTO settings VALUES (?,?)",(k,v))
    conn.commit()

def get_val(k,default=None):
    cursor.execute("SELECT value FROM settings WHERE key=?",(k,))
    r=cursor.fetchone()
    return r[0] if r else default

if get_val("afk") is None:
    set_val("afk","1")

if get_val("afk_text") is None:
    set_val("afk_text","👋 Я сейчас занят")

# ================= UI =================
def admin_panel():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📥 Входящие", callback_data="inbox")],
        [InlineKeyboardButton("🤖 AFK", callback_data="afk")],
        [InlineKeyboardButton("📊 Статистика", callback_data="stats")]
    ])

def inbox_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✍️ Ответить", callback_data="reply")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back")]
    ])

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global ADMIN_ID
    ADMIN_ID = update.effective_user.id

    await update.message.reply_text(
        "🚀 CRM+ SYSTEM ONLINE",
        reply_markup=admin_panel()
    )

# ================= HANDLE USER MSG =================
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global reply_to_user

    user = update.effective_user
    text = update.message.text or ""

    # save DB
    cursor.execute("INSERT INTO messages (user_id,name,text) VALUES (?,?,?)",
                   (user.id,user.full_name,text))
    conn.commit()

    # notify admin
    if ADMIN_ID:
        await context.bot.send_message(
            ADMIN_ID,
            f"📩 NEW MESSAGE\n👤 {user.full_name}\n🆔 {user.id}\n💬 {text}"
        )

    # AFK auto reply
    if get_val("afk") == "1":
        await update.message.reply_text(get_val("afk_text"))

# ================= BUTTONS =================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global reply_to_user

    q = update.callback_query
    await q.answer()

    if q.from_user.id != ADMIN_ID:
        return

    # 📥 inbox
    if q.data == "inbox":
        cursor.execute("SELECT name,text FROM messages ORDER BY id DESC LIMIT 5")
        rows = cursor.fetchall()

        text = "📥 INBOX:\n\n"
        for r in rows:
            text += f"👤 {r[0]}: {r[1]}\n\n"

        await q.edit_message_text(text, reply_markup=inbox_menu())

    # 🤖 AFK toggle
    elif q.data == "afk":
        set_val("afk","0" if get_val("afk")=="1" else "1")
        await q.edit_message_text("⚙️ AFK updated", reply_markup=admin_panel())

    # 📊 stats
    elif q.data == "stats":
        cursor.execute("SELECT COUNT(*) FROM messages")
        count = cursor.fetchone()[0]

        await q.edit_message_text(
            f"📊 TOTAL MESSAGES: {count}",
            reply_markup=admin_panel()
        )

    # 🔙 back
    elif q.data == "back":
        await q.edit_message_text("🚀 CRM+ PANEL", reply_markup=admin_panel())

    # ✍️ reply mode
    elif q.data == "reply":
        await q.edit_message_text("✍️ Напиши ID пользователя и сообщение через :\n\nПример:\n123456:Привет!")

# ================= ADMIN REPLY =================
async def admin_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global reply_to_user

    if update.effective_user.id != ADMIN_ID:
        return

    text = update.message.text

    # reply format
    if ":" in text:
        user_id, msg = text.split(":",1)

        await context.bot.send_message(chat_id=int(user_id), text=msg)
        await update.message.reply_text("✅ SENT")

# ================= APP =================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
app.add_handler(MessageHandler(filters.TEXT, admin_text))

print("🚀 CRM+ RUNNING")
app.run_polling()
