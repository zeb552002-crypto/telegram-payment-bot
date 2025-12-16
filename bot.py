import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import stripe
import paypalrestsdk

# ================== 🔴 TELEGRAM ==================
BOT_TOKEN = "🔴#TELEGRAM_BOT_TOKEN"

# ================== 🔴 STRIPE ==================
STRIPE_PUBLISHABLE_KEY = "🔴#STRIPE_DEMO_PUBLISHABLE_KEY"
STRIPE_SECRET_KEY = "🔴#STRIPE_DEMO_SECRET_KEY"
STRIPE_WEBHOOK_SECRET = "🔴#STRIPE_DEMO_WEBHOOK_SECRET"

stripe.api_key = STRIPE_SECRET_KEY

# ================== 🔴 PAYPAL ==================
PAYPAL_CLIENT_ID = "🔴#PAYPAL_DEMO_CLIENT_ID"
PAYPAL_CLIENT_SECRET = "🔴#PAYPAL_DEMO_CLIENT_SECRET"

paypalrestsdk.configure({
    "mode": "sandbox",  # live ke liye "live"
    "client_id": PAYPAL_CLIENT_ID,
    "client_secret": PAYPAL_CLIENT_SECRET
})

logging.basicConfig(level=logging.INFO)

# ================== SERVICES ==================
SERVICES = {
    "basic": {"name": "Basic Service", "price": 10},
    "premium": {"name": "Premium Service", "price": 20}
}

# ================== COMMANDS ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Basic Service - $10", callback_data="buy_basic")],
        [InlineKeyboardButton("Premium Service - $20", callback_data="buy_premium")]
    ]
    await update.message.reply_text(
        "Welcome 👋\nService choose karo:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ================== BUTTON HANDLER ==================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    service_key = query.data.replace("buy_", "")
    service = SERVICES[service_key]

    # Stripe Payment Link
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": service["name"]},
                "unit_amount": service["price"] * 100,
            },
            "quantity": 1,
        }],
        mode="payment",
        success_url="https://t.me/your_bot_username",
        cancel_url="https://t.me/your_bot_username",
    )

    await query.message.reply_text(
        f"Pay using Stripe 👇\n{session.url}\n\n"
        "Payment ke baad service confirm ho jayegi ✅"
    )

# ================== MAIN ==================
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
