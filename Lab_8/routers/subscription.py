from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from services.storage import Storage

router = Router(name="subscription")


@router.message(Command("subscribe"))
async def subscribe(message: Message, storage: Storage) -> None:
    storage.add_subscriber(message.chat.id)
    await message.answer(
        "Підписку увімкнено. Напишу сюди, коли Волиньобленерго змінить графік."
    )


@router.message(Command("unsubscribe"))
async def unsubscribe(message: Message, storage: Storage) -> None:
    if storage.remove_subscriber(message.chat.id):
        await message.answer("Сповіщення вимкнено.")
    else:
        await message.answer("Ви ще не підписані на сповіщення.")
