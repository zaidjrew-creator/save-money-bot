import telebot
from telebot import types
import requests
from bs4 import BeautifulSoup
import threading
import time
import re

BOT_TOKEN = "8712261482:AAFEpTyVMsP6pupD2AmgtTgOyvC7nq99Rck"
bot = telebot.TeleBot(BOT_TOKEN)

# قاموس لتخزين الأسعار
rates = {"بغداد": "جارٍ التحديث...", "أربيل": "جارٍ التحديث...", "النجف": "جارٍ التحديث..."}

def fetch_rates():
    global rates
    try:
        url = "https://t.me/s/dollariraqi"
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        soup = BeautifulSoup(response.content, 'html.parser')
        messages = soup.find_all('div', class_='tgme_widget_message_text')
        
        if messages:
            last_text = messages[-1].text
            # استخراج الأسعار بناءً على الكلمات المفتاحية
            if "بغداد" in last_text:
                match = re.search(r'بغداد.*?(\d{3}[\s,.]?\d{3})', last_text)
                if match: rates["بغداد"] = match.group(1)
            if "أربيل" in last_text:
                match = re.search(r'أربيل.*?(\d{3}[\s,.]?\d{3})', last_text)
                if match: rates["أربيل"] = match.group(1)
            if "النجف" in last_text:
                match = re.search(r'النجف.*?(\d{3}[\s,.]?\d{3})', last_text)
                if match: rates["النجف"] = match.group(1)
    except:
        pass

def auto_update():
    while True:
        fetch_rates()
        time.sleep(300) # تحديث كل 5 دقائق

threading.Thread(target=auto_update, daemon=True).start()

# --- الأزرار ---
def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(types.KeyboardButton("💵 أسعار الصرف"), types.KeyboardButton("ℹ️ عن Save Money"))
    markup.add(types.KeyboardButton("📞 تواصل مع الإدارة"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "أهلاً بك في بوت Save Money المحدث! 🚀", reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    if message.text == "💵 أسعار الصرف":
        msg = f"📊 **أسعار الدولار الحالية:**\n\n🏛 بغداد: {rates['بغداد']}\n🏢 أربيل: {rates['أربيل']}\n🕌 النجف: {rates['النجف']}"
        bot.reply_to(message, msg, parse_mode="Markdown")
    
    elif message.text == "ℹ️ عن Save Money":
        bot.reply_to(message, "براند Save Money: دليلك الذكي للتوفير ومتابعة أسواق العملة في العراق.")
    
    elif message.text == "📞 تواصل مع الإدارة":
        bot.reply_to(message, "للتواصل: @save_mony")

print("🚀 البوت يعمل الآن وبأتمتة كاملة للبورصات!")
bot.infinity_polling()