import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from config import BOT_TOKEN, TOTAL_BALLS, GROUP_CHAT_ID, WINNING_BALL, ADMIN_ID
from database import BallDatabase

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

db = BallDatabase()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    keyboard = []
    
    # Создаем кнопки для выбора шаров
    row = []
    for i in range(1, TOTAL_BALLS + 1):
        if db.is_ball_available(i):
            row.append(InlineKeyboardButton(f"🎄 {i}", callback_data=f"ball_{i}"))
        else:
            row.append(InlineKeyboardButton(f"✅ {i}", callback_data=f"taken_{i}"))
        
        if len(row) == 4:  # 4 кнопки в ряд
            keyboard.append(row)
            row = []
    
    if row:
        keyboard.append(row)
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"Привет, {user.first_name}! 👋\n"
        f"Выбери номер шара (от 1 до {TOTAL_BALLS}):\n"
        "🎄 - доступен\n✅ - уже выбран",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопок"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user = query.from_user
    
    if data.startswith("ball_"):
        ball_num = int(data.split("_")[1])
        
        if db.assign_ball(ball_num, user.id, user.full_name):
            if ball_num == WINNING_BALL:
                # Призовой шар!
                await query.edit_message_text(
                    f"🎉 ПОЗДРАВЛЯЕМ, {user.first_name}! 🎉\n"
                    f"Ты открыл(а) шар №{ball_num}!\n\n"
                    "👶 ЭТО МАЛЬЧИК! 👶\n\n"
                    "Сейчас объявлю всем в общем чате!"
                )
                # Отправляем сообщение в общий чат
                message_to_group = (
                    f"🎉 ВНИМАНИЕ! 🎉\n"
                    f"{user.full_name} открыл(а) шар №{ball_num}!\n"
                    f"👶 И ТАМ... МАЛЬЧИК! 👶\n\n"
                    f"Поздравляем будущих родителей! 💙"
                )
                try:
                    await context.bot.send_message(
                        chat_id=GROUP_CHAT_ID,
                        text=message_to_group
                    )
                except Exception as e:
                    logger.error(f"Не удалось отправить в общий чат: {e}")
            else:
                # Обычный шар
                message_to_user = f"Ты выбрал(а) шар №{ball_num}! 🎄 К сожалению, он пуст..."
                await query.edit_message_text(message_to_user, reply_markup=None)
                
                # Отправляем уведомление в общий чат
                stats = db.get_statistics()
                message_to_group = (
                    f"🎄 {user.full_name} открыл(а) шар №{ball_num}...\n"
                    f"И он оказался пустым! ❄️\n\n"
                    f"Осталось {stats['available']} загадочных шаров!"
                )
                try:
                    await context.bot.send_message(
                        chat_id=GROUP_CHAT_ID,
                        text=message_to_group
                    )
                except Exception as e:
                    logger.error(f"Не удалось отправить в общий чат: {e}")
        else:
            await query.edit_message_text("Этот шар уже занят! Выбери другой.")
    
    elif data.startswith("taken_"):
        ball_num = int(data.split("_")[1])
        ball_info = db.get_ball_info(ball_num)
        if ball_info:
            await query.answer(
                f"Этот шар уже выбрал(а) {ball_info['user_name']}",
                show_alert=True
            )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /stats - статистика"""
    stats_info = db.get_statistics()
    available = db.get_available_balls()
    
    message = (
        f"📊 Статистика игры:\n"
        f"Всего шаров: {stats_info['total']}\n"
        f"Открыто: {stats_info['opened']}\n"
        f"Осталось: {stats_info['available']}\n"
    )
    
    if available:
        message += f"\nДоступные номера: {', '.join(map(str, available))}"
    
    await update.message.reply_text(message)

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /reset - сброс игры (только для админа)"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("У вас нет прав администратора.")
        return
    
    db.reset_game()
    await update.message.reply_text("✅ Игра сброшена! Все шары снова доступны.")

async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /id - узнать ID чата"""
    chat_id = update.effective_chat.id
    await update.message.reply_text(f"ID этого чата: {chat_id}")

def main():
    """Запуск бота"""
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("reset", reset))
    application.add_handler(CommandHandler("id", get_id))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Запускаем бота
    print("🎄 Бот гендерпати запущен!")
    print("Нажмите Ctrl+C для остановки")
    print("Откройте Telegram и найдите своего бота")
    print("Напишите /start чтобы начать")
    
    application.run_polling()

if __name__ == "__main__":
    main()