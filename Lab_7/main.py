import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


async def start(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is not None:
        await update.message.reply_text(
            "Привіт! Надішли мені повідомлення, і я його повторю."
        )


async def echo(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is not None and update.message.text is not None:
        await update.message.reply_text(update.message.text)


def main() -> None:
    env_path = Path(__file__).with_name(".env")
    load_dotenv(dotenv_path=env_path)

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            f"Не знайдено TELEGRAM_BOT_TOKEN. Створи файл {env_path} "
            "на основі .env.example."
        )

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT, echo))
    application.run_polling()


if __name__ == "__main__":
    main()
