"""Telegram bot main entry point"""
from __future__ import annotations

from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

from app.config import settings
from app.bot.handlers.start import start_command
from app.bot.handlers.win import win_command
from app.bot.handlers.list import list_command
from app.bot.handlers.spiral import spiral_command
from app.bot.handlers.settings import settings_command
from app.bot.handlers.help import help_command
from app.bot.handlers.delete import delete_command
from app.bot.handlers.edit import edit_command, handle_edit_text
from app.bot.handlers.callbacks import handle_callback_query
from app.bot.handlers.test_reminder import test_reminder_command
from app.bot.handlers.feedback import feedback_command, viewfeedback_command
from app.bot.jobs.daily_reminder import send_daily_reminders
from app.utils.logger import setup_logger

# Set up centralized logging
logger = setup_logger("winping_bot")


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors in the bot"""
    logger.error(
        f"Error occurred: {context.error}",
        exc_info=context.error,
        extra={
            "update": str(update) if update else None,
            "user_id": update.effective_user.id if update and update.effective_user else None
        }
    )

    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Oops! Something went wrong. Please try again."
        )


async def send_reminders_callback(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Callback for daily reminder job"""
    await send_daily_reminders(context.bot)


def main() -> None:
    """Run the bot"""
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set in environment")
        return

    # Create application
    logger.info("Creating Telegram bot application")
    app = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # Register command handlers
    logger.info("Registering command handlers")
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("win", win_command))
    app.add_handler(CommandHandler("list", list_command))
    app.add_handler(CommandHandler("spiral", spiral_command))
    app.add_handler(CommandHandler("settings", settings_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("test", test_reminder_command))
    app.add_handler(CommandHandler("delete", delete_command))
    app.add_handler(CommandHandler("edit", edit_command))
    app.add_handler(CommandHandler("feedback", feedback_command))
    app.add_handler(CommandHandler("viewfeedback", viewfeedback_command))

    # Register callback query handler (for inline buttons)
    app.add_handler(CallbackQueryHandler(handle_callback_query))

    # Register message handler for edit text input (must be after commands)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_edit_text))

    # Register error handler
    app.add_error_handler(error_handler)
    logger.info("All handlers registered")

    # Set up daily reminder job (checks frequently for exact timing)
    if settings.JOB_QUEUE_ENABLED:
        from datetime import datetime
        job_queue = app.job_queue

        # Calculate seconds until the next minute boundary (XX:XX:00)
        now = datetime.now()
        seconds_to_next_minute = 60 - now.second

        # Run every minute to check for reminders
        # This ensures we can send at any user-specified time (e.g., 4:15 PM)
        job_queue.run_repeating(
            send_reminders_callback,
            interval=60,  # Every 60 seconds (1 minute)
            first=seconds_to_next_minute  # Start at next minute boundary
        )
        logger.info(f"📅 Daily reminder job scheduled (checks every minute, starting in {seconds_to_next_minute}s)")

    # Start polling (for development)
    logger.info("🤖 Bot starting...")
    logger.info("Press Ctrl+C to stop")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
