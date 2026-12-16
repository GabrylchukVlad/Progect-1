import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from routers.schedule import router as schedule_router
from routers.start import router as start_router
from routers.subscription import router as subscription_router
from services.schedule import ScheduleClient, watch_schedule
from services.storage import Storage

logger = logging.getLogger(__name__)
DEFAULT_CHECK_INTERVAL_SECONDS = 300


def get_check_interval() -> int:
    value = os.getenv("CHECK_INTERVAL_SECONDS", str(DEFAULT_CHECK_INTERVAL_SECONDS))
    try:
        interval = int(value)
    except ValueError as error:
        raise RuntimeError("CHECK_INTERVAL_SECONDS має бути цілим числом.") from error

    if interval < 60:
        raise RuntimeError("CHECK_INTERVAL_SECONDS не може бути меншим за 60 секунд.")
    return interval


async def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "Не задано TELEGRAM_BOT_TOKEN. Створіть файл .env за зразком .env.example."
        )
    interval_seconds = get_check_interval()

    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher()
    dispatcher.include_routers(start_router, schedule_router, subscription_router)

    storage = Storage(Path(__file__).with_name("bot_data.sqlite3"))
    storage.initialize()
    schedule_client = ScheduleClient()
    watcher_task = asyncio.create_task(
        watch_schedule(
            bot,
            storage,
            schedule_client,
            interval_seconds=interval_seconds,
        )
    )

    try:
        await dispatcher.start_polling(
            bot,
            storage=storage,
            schedule_client=schedule_client,
        )
    finally:
        watcher_task.cancel()
        try:
            await watcher_task
        except asyncio.CancelledError:
            pass
        await bot.session.close()
        logger.info("Бот зупинено.")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    asyncio.run(main())
