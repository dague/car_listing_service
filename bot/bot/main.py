import logging

from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from app.logging_config import setup_logging
from bot.config import get_bot_settings
from bot.handlers import handle_start, handle_message

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()

    settings = get_bot_settings()

    app = (
        ApplicationBuilder()
        .token(settings.telegram_bot_token)
        .build()
    )
    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot started, polling...")
    app.run_polling()


if __name__ == "__main__":
    main()
