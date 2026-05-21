from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
import os

'''TOKEN = os.getenv("TELEGRAM_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")'''

TOKEN = "8561761507:AAHYGsyqwCjcNQ_zhBRstWJgT0FFukViLhQ"
CHANNEL_ID = "@pokemonrestockita"

bot = Bot(token=TOKEN)


def format_price(value):
    if value is None:
        return "N/D"

    return f"{value:.2f}".replace(".", ",")


async def send_alert(product):
    alert_title = "🔥 <b>RESTOCK / OFFERTA TROVATA</b>"

    if product.get("price_anomaly"):
        discount = product.get("discount_percent", "")
        alert_title = f"🚨 <b>POSSIBILE ERRORE PREZZO -{discount}%</b>"

    avg_line = ""

    if product.get("average_price"):
        avg_line = f"📊 <b>Media storica:</b> {format_price(product.get('average_price'))}€"

    msg = f"""
{alert_title}

🎴 <b>{product['name']}</b>

💰 <b>Prezzo:</b> {format_price(product.get('price'))}€
{avg_line}
🏪 <b>Store:</b> {product['store']}

✅ <b>Disponibile ORA</b>
⚡ Stock potenzialmente limitato.
"""

    keyboard = [
        [InlineKeyboardButton("🛒 ACQUISTA ORA", url=product["url"])]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    if product.get("image_url"):
        await bot.send_photo(
            chat_id=CHANNEL_ID,
            photo=product["image_url"],
            caption=msg,
            parse_mode="HTML",
            reply_markup=reply_markup
        )
    else:
        await bot.send_message(
            chat_id=CHANNEL_ID,
            text=msg,
            parse_mode="HTML",
            reply_markup=reply_markup,
            disable_web_page_preview=False
        )