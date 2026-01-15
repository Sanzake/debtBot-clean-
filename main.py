import asyncio
from aiogram import Bot

from config import token
from database.db import init_db
from bot.handlers import register_handlers, Dispatcher


async def main():
    init_db()

    bot = Bot(token=token)
    dp = Dispatcher()
    register_handlers(dp)

    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
