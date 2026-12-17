from aiogram import Dispatcher

from trip_parser.bots.telegram.handlers import search, start, admin

from .middlewares import DatabaseMiddleware, UserMiddleware, AdminMiddleware


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher()

    # Подключаем MiddleWare
    dp.update.middleware(DatabaseMiddleware())
    dp.update.middleware(UserMiddleware())

    # TODO AdminMiddleWare
    admin.admin_router.message.middleware(AdminMiddleware())
    admin.admin_router.callback_query.middleware(AdminMiddleware())

    dp.include_routers(
        admin.admin_router,
        start.router,
        search.router,
    )

    return dp
