from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router(name="start")


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer(
        "Привіт! Я стежу за графіками відключень Волиньобленерго.\n\n"
        "/schedule — переглянути опубліковані графіки\n"
        "/subscribe — отримувати сповіщення про зміни\n"
        "/unsubscribe — вимкнути сповіщення\n\n"
        "Графіки перевіряються кожні 5 хвилин. Саме Волиньобленерго "
        "оновлює інформацію приблизно раз на годину."
    )
