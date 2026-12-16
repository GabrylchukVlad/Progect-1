from __future__ import annotations

import asyncio
from html import escape
import logging
from dataclasses import asdict, dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Any

import aiohttp
from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

if TYPE_CHECKING:
    from services.storage import Storage

logger = logging.getLogger(__name__)
API_URL = "https://api-voe-poweron.inneti.net/api/options"
API_ORIGIN = "https://api-voe-poweron.inneti.net"
SOURCE_URL = (
    "https://energy.volyn.ua/spozhyvacham/perervy-u-elektropostachanni/"
    "hrafik-vidkliuchen/"
)
SCHEDULE_KEYS = {
    "today": "pw_gpv_image_today",
    "tomorrow": "pw_gpv_image_tomorrow",
}


class ScheduleDataError(ValueError):
    """Raised when the publisher returns data in an unexpected format."""


@dataclass(frozen=True)
class ScheduleSnapshot:
    today_path: str
    today_updated: str
    tomorrow_path: str
    tomorrow_updated: str

    @property
    def today_url(self) -> str:
        return f"{API_ORIGIN}{self.today_path}"

    @property
    def tomorrow_url(self) -> str:
        return f"{API_ORIGIN}{self.tomorrow_path}"

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "ScheduleSnapshot":
        return cls(**data)


def _read_option(payload: Any, option_key: str) -> tuple[str, str]:
    if isinstance(payload, list):
        members = payload
    elif isinstance(payload, dict) and isinstance(payload.get("hydra:member"), list):
        members = payload["hydra:member"]
    else:
        raise ScheduleDataError(f"Некоректна відповідь API для {option_key}.")

    option = next(
        (
            member
            for member in members
            if isinstance(member, dict) and member.get("option_key") == option_key
        ),
        None,
    )
    if option is None:
        raise ScheduleDataError(f"Не знайдено графік {option_key}.")

    image_path = option.get("value")
    updated = option.get("date")
    if not isinstance(image_path, str) or not isinstance(updated, str):
        raise ScheduleDataError(f"Некоректні дані графіка {option_key}.")

    path = PurePosixPath(image_path)
    if (
        not image_path.startswith("/media/")
        or image_path.startswith("//")
        or ".." in path.parts
    ):
        raise ScheduleDataError(f"Некоректне посилання на графік {option_key}.")

    return image_path, updated


class ScheduleClient:
    async def fetch_snapshot(self) -> ScheduleSnapshot:
        timeout = aiohttp.ClientTimeout(total=20)
        headers = {"Accept": "application/ld+json, application/json"}
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            today_response, tomorrow_response = await asyncio.gather(
                self._get_option(session, SCHEDULE_KEYS["today"]),
                self._get_option(session, SCHEDULE_KEYS["tomorrow"]),
            )

        today_path, today_updated = _read_option(
            today_response, SCHEDULE_KEYS["today"]
        )
        tomorrow_path, tomorrow_updated = _read_option(
            tomorrow_response, SCHEDULE_KEYS["tomorrow"]
        )
        return ScheduleSnapshot(
            today_path=today_path,
            today_updated=today_updated,
            tomorrow_path=tomorrow_path,
            tomorrow_updated=tomorrow_updated,
        )

    @staticmethod
    async def _get_option(
        session: aiohttp.ClientSession, option_key: str
    ) -> Any:
        async with session.get(API_URL, params={"option_key": option_key}) as response:
            response.raise_for_status()
            try:
                payload = await response.json()
            except (aiohttp.ContentTypeError, ValueError) as error:
                raise ScheduleDataError(
                    f"API повернув некоректний JSON для {option_key}."
                ) from error
        return payload


def _change_message(snapshot: ScheduleSnapshot) -> str:
    return (
        "<b>Графік відключень оновлено</b>\n\n"
        f"На сьогодні: <a href=\"{escape(snapshot.today_url, quote=True)}\">"
        "переглянути графік</a>\n"
        f"Оновлено: {escape(snapshot.today_updated)}\n\n"
        f"На завтра: <a href=\"{escape(snapshot.tomorrow_url, quote=True)}\">"
        "переглянути графік</a>\n"
        f"Оновлено: {escape(snapshot.tomorrow_updated)}\n\n"
        f'<a href="{SOURCE_URL}">Сторінка Волиньобленерго</a>'
    )


async def watch_schedule(
    bot: Bot,
    storage: Storage,
    client: ScheduleClient,
    interval_seconds: int,
) -> None:
    while True:
        try:
            current = await client.fetch_snapshot()
            previous = storage.get_snapshot()
            if previous is None:
                storage.save_snapshot(current)
                logger.info("Збережено початковий знімок графіків.")
            elif current != previous:
                storage.save_snapshot(current)
                logger.info("Виявлено зміну графіків.")
                for chat_id in storage.get_subscribers():
                    try:
                        await bot.send_message(chat_id, _change_message(current))
                    except TelegramAPIError:
                        logger.exception(
                            "Не вдалося надіслати сповіщення чату %s.", chat_id
                        )
        except (ScheduleDataError, aiohttp.ClientError, asyncio.TimeoutError):
            logger.exception("Не вдалося перевірити графіки Волиньобленерго.")

        await asyncio.sleep(interval_seconds)
