import asyncio

from aiogram import Dispatcher

from app.database.models import async_main
from app.handlers import router, bot, loading_bot_reminds

dp = Dispatcher()


async def main():
    await async_main()
    dp.include_router(router)
    await loading_bot_reminds()
    await dp.start_polling(bot)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Exit')
