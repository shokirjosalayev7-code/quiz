import os
from dotenv import load_dotenv

# .env faylidagi o'zgaruvchilarni yuklash
load_dotenv()

TOKEN = os.getenv('BOT_TOKEN')

# Token tekshirish
if not TOKEN:
    raise ValueError(
        "❌ BOT_TOKEN topilmadi!\n"
        "Qadamlar:\n"
        "1. @BotFather ga /newbot yuboring\n"
        "2. Token oling\n"
        "3. .env faylidagi BOT_TOKEN ni o'zgarting\n"
        "4. Botni qayta ishga tushiring"
    )

if TOKEN.startswith("123456"):
    print("⚠️  Diqqat! Hozir test token ishlatilmoqda!")
    print("Haqiqiy token uchun @BotFather ga /newbot yuboring.")
