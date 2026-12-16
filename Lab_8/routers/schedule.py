import asyncio
from html import escape
import logging

import aiohttp
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from services.schedule import ScheduleClient, ScheduleDataError

router = Router(name="schedule")
logger = logging.getLogger(__name__)


@router.message(Command("schedule"))
async def show_schedule(message: Message, schedule_client: ScheduleClient) -> None:
    try:
        snapshot = await schedule_client.fetch_snapshot()
    except (ScheduleDataError, aiohttp.ClientError, asyncio.TimeoutError):
        logger.exception("Не вдалося завантажити графіки для команди /schedule.")
        await message.answer(
            "Зараз не вдалося отримати графіки. Спробуйте, будь ласка, пізніше."
        )
        return

    await message.answer(
        "<b>Опубліковані графіки Волиньобленерго</b>\n\n"
        f"На сьогодні: <a href=\"{escape(snapshot.today_url, quote=True)}\">"
        "переглянути графік</a>\n"
        f"Оновлено: {escape(snapshot.today_updated)}\n\n"
        f"На завтра: <a href=\"{escape(snapshot.tomorrow_url, quote=True)}\">"
        "переглянути графік</a>\n"
        f"Оновлено: {escape(snapshot.tomorrow_updated)}\n\n"
        '<a href="https://energy.volyn.ua/spozhyvacham/perervy-u-elektropostachanni/hrafik-vidkliuchen/">'
        "Сторінка Волиньобленерго</a>"
    )
