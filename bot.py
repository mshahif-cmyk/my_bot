# -*- coding: utf-8 -*-
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# تنظیمات لاگ
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# توکن ربات
TOKEN = "9064599456:AAHSNV2-PablYtaXBN7DOcTNrf57_2BFKAs"

# دیتای پرونده‌ها
CASES_DATA = {
    "001": {"hint": "فقط کافیه نقاط رو روی نمودار رسم کنی تا یک شکل ظاهر بشه و بفهمی کی قاتل هست!", "suspect_1": "رادمان", "suspect_2": "سارا", "suspect_3": "امیر", "killer": "سارا"},
    "002": {"hint": "معما بر اساس خط بریل فارسی هست. فقط بر اساس شکل باید بفهمی کدوم حرف رو داره نشون میده! حروف رو کنار هم بزار تا قاتل معلوم بشه!", "suspect_1": "سایه", "suspect_2": "سبحان", "suspect_3": "نغمه", "killer": "سبحان"},
    "003": {"hint": "بهتره به وسواس زمانی دقت کنی و اون رو روی بسته های پستی مدنظر داشته باشی!", "suspect_1": "رضا", "suspect_2": "مریم", "suspect_3": "هاشم", "killer": "رضا"},
    "004": {"hint": "فقط کافیه نقاط رو روی نمودار رسم کنی تا یک شکل ظاهر بشه و بفهمی کی قاتل هست!", "suspect_1": "پوریا", "suspect_2": "سایه", "suspect_3": "حامد", "killer": "پوریا"},
    "005": {"hint": "مثل جدول سودوکو هست. ریلها رو بر اساس اعداد سطر و ستون به هم وصل کن و جاهایی که ریل قطار رد شده رو با جدول حروف مقایسه کن!", "suspect_1": "احسان", "suspect_2": "سایه", "suspect_3": "مجتبی", "killer": "مجتبی"},
    "006": {"hint": "به کلمه حروف ابجد دقت کن. هر عدد در ابجد یک حرف هست. همین!", "suspect_1": "صابر", "suspect_2": "بهار", "suspect_3": "تراب", "killer": "صابر"},
    "007": {"hint": "حروف اول عناصر رو در بیار و باجابجایی و سعی و خطا به یک کلمه فینگلیسی برسی که قاتل رو معلوم میکنه!", "suspect_1": "سایه", "suspect_2": "ریحانه", "suspect_3": "سهراب", "killer": "ریحانه"},
    "008": {"hint": "به غذاهایی که خط کشده شده دقت کن. همه غذاها مربوط به یک کشور خاص هست که یک ویژگی داره! از طریق همین ویژگی قاتل رو پیدا کن!", "suspect_1": "سامان", "suspect_2": "سارا", "suspect_3": "میلاد", "killer": "میلاد"},
    "009": {"hint": "هر کدوم از حروف یونانی معما، حرف چندم جدول حروف الفبای خودشونه!", "suspect_1": "24", "suspect_2": "36", "suspect_3": "42", "killer": "24"},
    "010": {"hint": "از حروف الفبای فارسی استفاده کن و حرف قبلی رو در سرجاش قرار بده!", "suspect_1": "احمد", "suspect_2": "ستایش", "suspect_3": "ناصر", "killer": "ستایش"},
    "011": {"hint": "از کد مورس انگلیسی استفاده کن. هر کدوم یک حرف انگلیسی هست که با کنار هم قراردادنش قاتل مشخص میشه!", "suspect_1": "کمال", "suspect_2": "سایه", "suspect_3": "علی", "killer": "علی"},
    "012": {"hint": "رسیدهایی که مربوط به تاریخ قتل هست، مبدا و مقصدشون رو روی نقشه بهم وصل کن تا نام قاتل مشخص بشه!", "suspect_1": "کیان", "suspect_2": "ماهان", "suspect_3": "بهزاد", "killer": "ماهان"},
    "013": {"hint": "هر ایموجی بخشی از یک کلمه هست. کلمات رو پیدا کن تا قاتل مشخص بشه!", "suspect_1": "کامران", "suspect_2": "سیامک", "suspect_3": "توران", "killer": "کامران"},
    "014": {"hint": "در عکس یک وسیله هست که به ویژگی قاتل اشاره داره. همین!", "suspect_1": "سینا", "suspect_2": "وحید", "suspect_3": "نیما", "killer": "نیما"},
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for case_id in sorted(CASES_DATA.keys()):
        keyboard.append([InlineKeyboardButton(f"📂 پرونده {case_id}", callback_data=f"case_{case_id}")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🕵️‍♂️ به مرکز کارآگاهی خوش آمدید.\nلطفاً یک پرونده را انتخاب کنید:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("case_"):
        case_id = data.split("_")[1]
        keyboard = [
            [InlineKeyboardButton("🔍 مشاهده راهنمایی", callback_data=f"hint_{case_id}")],
            [InlineKeyboardButton("👥 معرفی مظنونین", callback_data=f"suspects_{case_id}")],
            [InlineKeyboardButton("⬅️ بازگشت", callback_data="main_menu")]
        ]
        await query.edit_message_text(text=f"🔎 پرونده {case_id}\nچه کاری می‌خواهید انجام دهید؟", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("hint_"):
        case_id = data.split("_")[1]
        await query.edit_message_text(text=f"💡 راهنمایی:\n{CASES_DATA[case_id]['hint']}", 
                                      reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ بازگشت", callback_data=f"case_{case_id}")]]))

    elif data.startswith("suspects_"):
        case_id = data.split("_")[1]
        case = CASES_DATA[case_id]
        keyboard = []
        for i in range(1, 4):
            name = case[f"suspect_{i}"]
            keyboard.append([InlineKeyboardButton(f"👤 {name}", callback_data=f"guess_{case_id}_{name}")])
        keyboard.append([InlineKeyboardButton("⬅️ بازگشت", callback_data=f"case_{case_id}")])
        await query.edit_message_text(text="👥 مظنونین این پرونده عبارتند از:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("guess_"):
        _, case_id, guessed = data.split("_")
        if guessed == CASES_DATA[case_id]["killer"]:
            res = f"🎉 درست بود! قاتل واقعاً {guessed} بود."
        else:
            res = f"❌ اشتباه بود! {guessed} قاتل نبود."
        await query.edit_message_text(text=res, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ بازگشت به لیست", callback_data="main_menu")]]))

    elif data == "main_menu":
        keyboard = [[InlineKeyboardButton(f"📂 پرونده {cid}", callback_data=f"case_{cid}")] for cid in sorted(CASES_DATA.keys())]
        await query.edit_message_text("لطفاً یک پرونده را انتخاب کنید:", reply_markup=InlineKeyboardMarkup(keyboard))

def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    print("Bot is starting...")
    application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
