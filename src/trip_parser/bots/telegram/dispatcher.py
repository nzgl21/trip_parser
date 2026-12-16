from aiogram import Dispatcher

from trip_parser.bots.telegram.handlers import search, start

from .middlewares import DatabaseMiddleware, UserMiddleware


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher()

    # Подключаем MiddleWare
    dp.update.middleware(DatabaseMiddleware())
    dp.update.middleware(UserMiddleware())

    dp.include_routers(start.router, search.router)

    return dp
