TOKEN = "8365752104:AAGM9Cz0GJ4lyys6Yo3hJ0S7gYZq1SMSwPc"
ADMIN_ID = 1616278621  # ضع رقم الآدمن هنا (بدون علامات اقتباس)
PORT = 8080  # المنفذ لتشغيل Flask
DATA_FILE = "inquiries.json"
SERVICES_FILE = "services.json"


# support_bot.py
import os, json, random, threading
from datetime import datetime, timezone
from telegram import ReplyKeyboardMarkup, Update, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from flask import Flask, jsonify

# ===============================

GENERAL_RESPONSES = [
    "مرحبًا! كيف يمكنني مساعدتك اليوم؟ 😊",
    "أهلاً! يمكنك كتابة أي استفسار أو طلب خدمة مباشرة.",
    "سعيد برؤيتك! اختر الخدمة من القائمة أدناه."
]

# ===============================
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"requests": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def load_services():
    if not os.path.exists(SERVICES_FILE):
        sample = {
            "تقارير": "إرسال تقارير جاهزة أو إنشاء تقارير جديدة.",
            "نماذج": "نماذج Word، Excel، PDF جاهزة.",
            "مشاريع": "عرض المشاريع الحالية أو طلب مشروع جديد.",
            "عروض تقديمية": "عروض PowerPoint جاهزة.",
            "تصاميم": "تصاميم جرافيك و UI/UX."
        }
        with open(SERVICES_FILE, "w", encoding="utf-8") as f:
            json.dump(sample, f, ensure_ascii=False, indent=2)
        return sample
    with open(SERVICES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# ===============================
# Flask API
app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"status": "running"}), 200

def run_flask():
    app.run(host="0.0.0.0", port=PORT)

# ===============================
# Telegram Bot Handlers
# ===============================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    services = load_services()
    kb = [[KeyboardButton(name)] for name in services.keys()]
    reply_markup = ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=False)
    await update.message.reply_text(
        "👋 أهلاً بك في بوت الدعم!\nاختر الخدمة من القائمة أدناه:",
        reply_markup=reply_markup
    )

async def msg_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text.strip()
    services = load_services()

    # زر رجوع
    if text.lower() == "رجوع":
        kb = [[KeyboardButton(name)] for name in services.keys()]
        reply_markup = ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=False)
        await update.message.reply_text("🔙 تم الرجوع للقائمة الرئيسية:", reply_markup=reply_markup)
        return

    # الردود العامة (تحية)
    greetings = ["مرحبا", "اهلا", "هلا", "سلام", "أهلاً"]
    if any(word.lower() in text.lower() for word in greetings):
        await update.message.reply_text(random.choice(GENERAL_RESPONSES))
        return

    # إذا اختار المستخدم خدمة موجودة
    if text in services:
        kb = [
            [KeyboardButton("حجز الخدمة")],
            [KeyboardButton("طلب أو استفسر فريق الدعم")],
            [KeyboardButton("رجوع")]
        ]
        reply_markup = ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=False)
        await update.message.reply_text(f"💡 {text}:\n{services[text]}", reply_markup=reply_markup)
        return

    # أي رسالة أخرى = استفسار عام
    data = load_data()
    entry = {
        "user_id": user.id,
        "name": user.full_name,
        "username": user.username,
        "message": text,
        "time": datetime.now(timezone.utc).isoformat(),
        "type": "استفسار",
        "handled": False
    }
    data["requests"].append(entry)
    save_data(data)

    kb = [[KeyboardButton(name)] for name in services.keys()]
    await update.message.reply_text(
        "⚠️ لم أفهم طلبك تمامًا.\nيمكنك اختيار خدمة من القائمة.",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=False)
    )

    # إشعار الأدمن
    try:
        await context.bot.send_message(
            ADMIN_ID,
            f"🔔 طلب جديد من {user.full_name} ({user.id}):\n{text}"
        )
    except Exception as e:
        print("notify admin error:", e)

# ===============================
def main():
    threading.Thread(target=run_flask, daemon=True).start()
    app_tg = ApplicationBuilder().token(TOKEN).build()
    app_tg.add_handler(CommandHandler("start", start))
    app_tg.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, msg_handler))
    print("✅ Bot running (polling)...")
    app_tg.run_polling()

if __name__ == "__main__":
    main()
