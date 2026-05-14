import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ConversationHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# Токен будем брать из переменной окружения (безопасно)
TOKEN = os.getenv("8286063360:AAFNTOsaw7dE7bo7AAfMk536-iUyw6r1UDE", "8286063360:AAFNTOsaw7dE7bo7AAfMk536-iUyw6r1UDE")

# Состояние для диалога ввода кода
TYPING_CODE = 1

# --- Данные гусей ---
# Замените коды и описания на свои!
goose_data = {
    "GUS001": {
        "name": "Гусь-астронавт",
        "rarity": "Легендарный",
        "number": 1,
        "description": "В скафандре, смотрит на звёзды.",
    },
    "GUS002": {
        "name": "Гусь-художник",
        "rarity": "Редкий",
        "number": 2,
        "description": "Рисует закат акварелью.",
    },
    "GUS003": {
        "name": "Гусь-пират",
        "rarity": "Эпический",
        "number": 3,
        "description": "С повязкой на глазу и картой сокровищ.",
    },
    # Добавьте всех 12 гусей...
}

# Здесь будем хранить, какие коды уже вводили (найденные гуси)
found_codes = set()

# ------------------- Клавиатуры -------------------
def main_menu_keyboard():
    """Главное меню с двумя кнопками."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("ℹ️ Информация", callback_data="info")],
        [InlineKeyboardButton("🔍 Ввод кода гуся", callback_data="enter_code")],
    ])

def back_keyboard():
    """Кнопка 'Назад в меню'."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Назад в меню", callback_data="back_menu")]
    ])

# ------------------- Обработчики -------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start – приветствие и меню."""
    await update.message.reply_text(
        "🦆 *Привет! Я бот для мероприятия «Гусиная охота»!*\n\n"
        "По территории спрятаны 12 уникальных гусей. Найди их, отсканируй QR-код и введи код в бота, чтобы узнать, какой гусь тебе попался.\n\n"
        "Выбери действие:",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown",
    )

async def info_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает информацию об ивенте."""
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "📢 *Об ивенте*\n\n"
        "По учебному заведению спрятаны 12 3D-печатных гусей с уникальными QR-кодами.\n"
        "Когда найдёшь гуся – отсканируй код и введи его в бота. Ты узнаешь его имя, редкость и интересный факт.\n"
        "Собери всю коллекцию! 🎉",
        reply_markup=back_keyboard(),
        parse_mode="Markdown",
    )

async def enter_code_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начинает диалог ввода кода."""
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Введи код гуся (например, `GUS001`):\n"
        "Или нажми /cancel для отмены.",
        parse_mode="Markdown",
    )
    return TYPING_CODE

async def receive_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает введённый код."""
    code = update.message.text.strip().upper()
    if code in goose_data:
        goose = goose_data[code]
        if code not in found_codes:
            found_codes.add(code)

        # Формируем ответ
        response = (
            f"🎉 *Гусь найден!*\n\n"
            f"• *Название:* {goose['name']}\n"
            f"• *Редкость:* {goose['rarity']}\n"
            f"• *Номер:* {goose['number']} / 12\n"
            f"• *Описание:* _{goose['description']}_\n\n"
            f"📊 *Всего найдено уникальных гусей:* {len(found_codes)}/12"
        )
        await update.message.reply_text(
            response,
            reply_markup=back_keyboard(),
            parse_mode="Markdown",
        )
        return ConversationHandler.END
    else:
        await update.message.reply_text(
            "❌ Такого кода нет. Проверь правильность и попробуй ещё раз.\n"
            "Для отмены нажми /cancel.",
        )
        return TYPING_CODE  # ждём новый код

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отменяет ввод кода."""
    await update.message.reply_text(
        "Ввод кода отменён.",
        reply_markup=main_menu_keyboard(),
    )
    return ConversationHandler.END

async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Возвращает в главное меню."""
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Выбери действие:",
        reply_markup=main_menu_keyboard(),
    )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /stats – показывает прогресс."""
    await update.message.reply_text(
        f"🔍 Найдено уникальных гусей: *{len(found_codes)} / 12*",
        parse_mode="Markdown",
    )

# ------------------- Запуск -------------------
def main():
    app = Application.builder().token(TOKEN).build()

    # ConversationHandler для ввода кода
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(enter_code_start, pattern="^enter_code$")],
        states={
            TYPING_CODE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_code)
            ]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    # Регистрируем обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CallbackQueryHandler(info_handler, pattern="^info$"))
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_menu$"))
    app.add_handler(conv_handler)

    # Запуск поллинга
    app.run_polling()

if __name__ == "__main__":
    main()