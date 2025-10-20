import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import urllib.parse
import os

# Токен из переменных окружения Railway
BOT_TOKEN = os.getenv('8359556045:AAGtbHFeFWOnagRdclwlV7fvktVbmSQIK8A')
EMAIL = "pavel.demyashev@gazprombank.ru"
PREFIX = "tgmsbj"

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class EmailBot:
    def __init__(self):
        self.user_data = {}
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start"""
        user = update.effective_user
        
        keyboard = [
            [InlineKeyboardButton("📧 Отправить письмо", callback_data="send_email")],
            [InlineKeyboardButton("💼 Вопрос по проекту", callback_data="project")],
            [InlineKeyboardButton("🆘 Техподдержка", callback_data="support")],
            [InlineKeyboardButton("💡 Предложение", callback_data="suggestion")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"👋 Привет, {user.first_name}!\n\n"
            f"📧 Я бот для отправки писем\n\n"
            f"📨 *Кому:* `{EMAIL}`\n"
            f"🏷️ *Префикс:* `{PREFIX}`\n\n"
            f"Выберите действие:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def email_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /email"""
        await self.start(update, context)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /help"""
        help_text = (
            "📋 *Справка по Email боту:*\n\n"
            "`/start` - главное меню\n"
            "`/email` - отправить письмо\n"
            "`/help` - эта справка\n\n"
            f"📨 *Получатель:* `{EMAIL}`\n"
            f"🏷️ *Префикс тем:* `{PREFIX}`\n\n"
            "💡 *Как работает:*\n"
            "1. Выберите тему письма\n"
            "2. Нажмите кнопку отправки\n"
            "3. Откроется ваш почтовый клиент"
        )
        
        keyboard = [[InlineKeyboardButton("📧 Начать отправку", callback_data="send_email")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(help_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик нажатий кнопок"""
        query = update.callback_query
        await query.answer()
        user_id = query.from_user.id
        
        if query.data == "send_email":
            self.user_data[user_id] = {"step": "waiting_subject"}
            await query.edit_message_text(
                "✏️ *Введите тему письма:*\n\n"
                f"Префикс `{PREFIX}` будет добавлен автоматически.\n"
                "Например: `вопрос по проекту XYZ`",
                parse_mode='Markdown'
            )
        
        elif query.data in ["project", "support", "suggestion"]:
            await self.send_predefined_email(query, query.data)
    
    async def send_predefined_email(self, query, email_type):
        """Отправка письма с предопределенной темой"""
        topics = {
            "project": "вопрос по проекту",
            "support": "техническая поддержка", 
            "suggestion": "предложение"
        }
        
        topic = topics.get(email_type, "обращение")
        full_subject = f"{PREFIX} {topic}"
        
        # Кодируем для URL
        subject_encoded = urllib.parse.quote(full_subject)
        mailto_url = f"mailto:{EMAIL}?subject={subject_encoded}"
        
        keyboard = [
            [InlineKeyboardButton("📧 Открыть почтовый клиент", url=mailto_url)],
            [InlineKeyboardButton("🔄 Выбрать другую тему", callback_data="send_email")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"✅ *Письмо готово к отправке!*\n\n"
            f"📨 *Кому:* `{EMAIL}`\n"
            f"📋 *Тема:* `{full_subject}`\n\n"
            f"Нажмите кнопку ниже чтобы открыть ваш почтовый клиент:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def message_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = update.effective_user.id
        text = update.message.text.strip()
        
        if user_id not in self.user_data:
            await update.message.reply_text(
                "Используйте /start для начала работы или /help для справки."
            )
            return
        
        user_state = self.user_data[user_id]
        
        if user_state["step"] == "waiting_subject":
            # Пользователь ввел тему
            full_subject = f"{PREFIX} {text}"
            
            # Кодируем для URL
            subject_encoded = urllib.parse.quote(full_subject)
            mailto_url = f"mailto:{EMAIL}?subject={subject_encoded}"
            
            keyboard = [
                [InlineKeyboardButton("📧 Отправить письмо", url=mailto_url)],
                [InlineKeyboardButton("🔄 Начать заново", callback_data="send_email")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"✅ *Письмо готово к отправке!*\n\n"
                f"📨 *Кому:* `{EMAIL}`\n"
                f"📋 *Тема:* `{full_subject}`\n\n"
                f"Нажмите кнопку ниже чтобы открыть ваш почтовый клиент:",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
            
            # Очищаем данные пользователя
            del self.user_data[user_id]

def run_bot():
    """Функция для запуска бота"""
    print("=" * 50)
    print("🚀 EMAIL BOT STARTING ON RAILWAY...")
    print(f"📧 Email: {EMAIL}")
    print(f"🏷️ Prefix: {PREFIX}")
    print("=" * 50)
    
    if not BOT_TOKEN:
        print("❌ ERROR: BOT_TOKEN not found in environment variables!")
        return
    
    application = Application.builder().token(BOT_TOKEN).build()
    bot = EmailBot()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CommandHandler("email", bot.email_command))
    application.add_handler(CommandHandler("help", bot.help_command))
    application.add_handler(CallbackQueryHandler(bot.button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.message_handler))
    
    print("✅ EMAIL BOT IS RUNNING ON RAILWAY!")
    application.run_polling()

if __name__ == '__main__':
    run_bot()