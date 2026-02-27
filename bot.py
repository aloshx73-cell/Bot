import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

# توكن البوت الخاص بك
TOKEN = '8649122111:AAGblKWtDOfbIjgvxzFQvSjzONwbSafhLjw'

# تعريف مراحل المحادثة
BUY_QTY, BUY_PRICE, SELL_QTY, SELL_PRICE = range(4)

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("مرحباً بك! فلنحسب صفقة DT الجديدة.\n\nكم هي **الكمية المشتراة**؟")
    return BUY_QTY

async def get_buy_qty(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['buy_qty'] = float(update.message.text)
        await update.message.reply_text("تمام، كم كان **سعر الشراء**؟")
        return BUY_PRICE
    except ValueError:
        await update.message.reply_text("يرجى إدخال رقم صحيح للكمية.")
        return BUY_QTY

async def get_buy_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['buy_price'] = float(update.message.text)
        await update.message.reply_text("كم هي **الكمية المراد بيعها**؟")
        return SELL_QTY
    except ValueError:
        await update.message.reply_text("يرجى إدخال رقم صحيح للسعر.")
        return BUY_PRICE

async def get_sell_qty(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['sell_qty'] = float(update.message.text)
        await update.message.reply_text("وأخيراً، كم هو **سعر البيع** المتوقع؟")
        return SELL_PRICE
    except ValueError:
        await update.message.reply_text("يرجى إدخال رقم صحيح للكمية.")
        return SELL_QTY

async def get_sell_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['sell_price'] = float(update.message.text)
        
        b_qty = context.user_data['buy_qty']
        b_price = context.user_data['buy_price']
        s_qty = context.user_data['sell_qty']
        s_price = context.user_data['sell_price']
        fee = 0.5 # رسوم الاستلام والإرسال

        total_cost = b_qty * b_price
        # خصم الرسوم مرتين (0.5 عند الاستلام و 0.5 عند الإرسال)
        net_qty_sold = s_qty - (fee * 2)
        total_revenue = net_qty_sold * s_price
        
        net_profit = total_revenue - total_cost
        roi = (net_profit / total_cost) * 100 if total_cost != 0 else 0

        result = (
            f"📊 **تحليل الصفقة (حساب آلي للرسوم):**\n"
            f"━━━━━━━━━━━━━━\n"
            f"⛽ رسوم الشبكة: 1.00 DT (مخصومة)\n"
            f"💰 إجمالي التكلفة: {total_cost:,.2f}\n"
            f"💵 الصافي المستلم: {total_revenue:,.2f}\n"
            f"━━━━━━━━━━━━━━\n"
            f"✅ **صافي الربح:** {net_profit:,.2f}\n"
            f"📈 **العائد (ROI):** {roi:.2f}%\n"
            f"━━━━━━━━━━━━━━\n"
            "أرسل /start لحساب صفقة جديدة."
        )
        await update.message.reply_text(result, parse_mode='Markdown')
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("يرجى إدخال رقم صحيح للسعر.")
        return SELL_PRICE

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("تم إلغاء العملية.")
    return ConversationHandler.END

def main():
    application = Application.builder().token(TOKEN).build()
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            BUY_QTY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_buy_qty)],
            BUY_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_buy_price)],
            SELL_QTY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_sell_qty)],
            SELL_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_sell_price)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    application.add_handler(conv_handler)
    application.run_polling()

if __name__ == '__main__':
    main()
