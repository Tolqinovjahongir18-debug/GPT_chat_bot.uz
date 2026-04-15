import asyncio
import logging
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from config import BOT_TOKEN, CHANNEL_ID, CHANNEL_LINK
from gpt_api import ask_gpt

# Loglarni yoqish (xatolarni terminalda ko'rish uchun juda muhim)
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 🔹 Menyu tugmalari
main_menu = ReplyKeyboardMarkup(
    [
        ["💬 GPT bilan suhbat"],
        ["📋 Menyu", "ℹ️ Bot haqida"],
        ["👤 Mening ma'lumotlarim", "🆘 Yordam"]
    ],
    resize_keyboard=True
)


# 🔹 Obuna tekshirish (Kesh bilan ishlash yaxshi bo'lardi, lekin hozircha shunday qoldiramiz)
async def check_subscription(user_id, bot):
    if not CHANNEL_ID:
        return True
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception as e:
        logging.error(f"Obuna tekshirishda xato: {e}")
        return False


# 🔹 /start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    # Chat rejimini reset qilish
    context.user_data["chat_mode"] = False

    is_subscribed = await check_subscription(user_id, context.bot)

    if not is_subscribed:
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Kanalga obuna bo'lish", url=CHANNEL_LINK)],
            [InlineKeyboardButton("✅ Tekshirish", callback_data="check_sub")]
        ])
        await update.message.reply_text(
            "👋 Assalomu alaykum!\nBotdan foydalanish uchun kanalga obuna bo'ling 👇",
            reply_markup=buttons
        )
        return

    await update.message.reply_text(
        "🎉 Xush kelibsiz! Quyidagi menyudan tanlang:",
        reply_markup=main_menu
    )


# 🔹 Callback — obuna tekshirish
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    # "✅ Tekshirish" bosilganda
    if query.data == "check_sub":
        is_subscribed = await check_subscription(user_id, context.bot)
        if is_subscribed:
            await query.answer("Rahmat, obuna tasdiqlandi!")
            await query.edit_message_text("✅ Obuna tasdiqlandi!")
            await context.bot.send_message(
                chat_id=user_id,
                text="🎉 Bot ishga tushdi! Marhamat:",
                reply_markup=main_menu
            )
        else:
            await query.answer("🚫 Hali obuna bo'lmadingiz!", show_alert=True)


# 🔹 Xabarlar ishlovchisi
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    user = update.effective_user

    # 1. Obuna tekshirish
    is_subscribed = await check_subscription(user_id, context.bot)
    if not is_subscribed:
        buttons = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Kanalga obuna bo'lish", url=CHANNEL_LINK)],
            [InlineKeyboardButton("✅ Tekshirish", callback_data="check_sub")]
        ])
        await update.message.reply_text("🚫 Avval kanalga obuna bo'ling 👇", reply_markup=buttons)
        return

    # 2. Menyu mantiqi
    if text == "📋 Menyu":
        context.user_data["chat_mode"] = False  # GPT rejimidan chiqish
        await update.message.reply_text("📋 Asosiy menyuga qaytdingiz:", reply_markup=main_menu)

    elif text == "ℹ️ Bot haqida":
        await update.message.reply_text("🤖 Bu bot GPT sun'iy intellekti yordamida ishlaydi.")

    elif text == "👤 Mening ma'lumotlarim":
        await update.message.reply_text(f"🪪 Ism: {user.full_name}\nID: {user.id}")

    elif text == "💬 GPT bilan suhbat":
        context.user_data["chat_mode"] = True
        await update.message.reply_text(
            "🧠 GPT rejimi yoqildi! Savolingizni yozing.\n❌ Chiqish uchun '📋 Menyu' tugmasini bosing."
        )

    # 3. GPT bilan muloqot
    elif context.user_data.get("chat_mode"):
        # "Typing..." effektini ko'rsatish (Professional ko'rinadi)
        await context.bot.send_chat_action(chat_id=user_id, action="typing")

        try:
            # ask_gpt funksiyasi await qilinishi shart!
            # Agar ask_gpt async bo'lmasa, u botni sekinlashtiradi
            answer = await ask_gpt(text)
            await update.message.reply_text(answer)
        except Exception as e:
            logging.error(f"GPT Error: {e}")
            await update.message.reply_text("❌ GPT javob berishda xatolik yuz berdi.")

    else:
        await update.message.reply_text(
            "❗ Iltimos, menyudan birortasini tanlang yoki '💬 GPT bilan suhbat' rejimiga o'ting.")


# 🔹 Asosiy funksiya
def main():
    # Concurrent o'chirish (bitta foydalanuvchi bir vaqtda bir nechta xabar yozsa xatolik bermasligi uchun)
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("🚀 Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()