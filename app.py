import asyncio
import schedule

from loader import bot, dp, i18n
from main import router as m_router
from middlewares.language import LanguageMiddleware

from roles.base import (
    convert_task_hl, finish_task_hl, get_location_hl, main_hl, my_tasks_hl,
    view_tasks_hl, register_ur_hl, task0_bs_hl, user_mng_hl, give_up_task_hl,
    given_up_tasks_hl, daily_report_hl, change_language_hl, confirm_task_hl,
    create_client_hl, logout_hl, edit_task_hl, delete_task_hl, message_from_group,
    reloader_hl,
)
from roles.dev import query_hl

from utils.database_dumper import dump_and_send
from utils.notifier import failed_notifier
from utils.task_finisher import task_finisher



async def schedule_task_for_inactivate():
    while True:
        schedule.run_pending()
        await asyncio.sleep(1)


async def main():
    dp.include_routers(
        m_router,

        convert_task_hl.router,
        finish_task_hl.router,
        get_location_hl.router,
        main_hl.router,
        my_tasks_hl.router,
        view_tasks_hl.router,
        register_ur_hl.router,
        task0_bs_hl.router,
        user_mng_hl.router,
        give_up_task_hl.router,
        given_up_tasks_hl.router,
        daily_report_hl.router,
        change_language_hl.router,
        confirm_task_hl.router,
        create_client_hl.router,
        logout_hl.router,
        edit_task_hl.router,
        delete_task_hl.router,
        message_from_group.router,
        reloader_hl.router,

        ### DEV
        query_hl.router

    )
    dp.update.middleware(middleware=LanguageMiddleware(i18n))
    await dp.start_polling(bot)

async def init():
    schedule.every().day.at("01:00").do(lambda: asyncio.create_task(dump_and_send()))
    schedule.every().day.at("00:00").do(lambda: asyncio.create_task(task_finisher()))
    schedule.every().day.at("12:00").do(lambda: asyncio.create_task(failed_notifier()))
    
    await asyncio.gather(main(), schedule_task_for_inactivate())

if __name__ == '__main__':
    try:
        asyncio.run(init())
    except Exception as _:
        pass
