from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import user_mng_kb
from filters.role import RoleFilter
from main import start_command

from roles.base.confirm_task_hl import confirm_task_0_cli_name_search
from roles.base.daily_report_hl import create_daily_report_cli_name_search
from roles.base.edit_task_hl import edit_task_cli_name_search
from roles.base.given_up_tasks_hl import given_up_tasks_callback
from roles.base.my_tasks_hl import my_tasks_callback
from roles.base.task0_bs_hl import create_task_0_cli_name_search
from roles.base.view_tasks_hl import view_tasks_callback, second_interval_handler, view_tasks_int_callback_

from utils.validator import vld
from loader import _

router = Router()


@router.callback_query(F.data == 'home', RoleFilter([0, 1, 2, 3, 4]))
async def home_callback(call: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await vld(o=call, u=call.from_user)
    await start_command(message=call.message, state=state, user=call.from_user)


@router.callback_query(F.data == 'user_management', RoleFilter([0, 1, 2]))
async def user_management_callback(call: types.CallbackQuery, state: FSMContext):
    await state.clear()
    u_data = await vld(o=call, u=call.from_user)
    await call.message.edit_text(
        _("Choose one") + " 👇",
        reply_markup=await user_mng_kb(u=u_data)
    )


@router.callback_query(F.data.startswith("page_"))
async def page_callback(call: types.CallbackQuery, state: FSMContext):
    await call.answer()
    _, page_str, type_data = call.data.split("_", 2)
    page = int(page_str)

    simple_handlers = {
        'task0': my_tasks_callback,
        'task0-2': view_tasks_callback,
        'task0-4': given_up_tasks_callback,
    }
    if type_data in simple_handlers:
        await simple_handlers[type_data](call=call, page=page)
        return

    if type_data.startswith('task0-3'):
        _, start, end = type_data.split('+', 2)
        await second_interval_handler(
            message=call.message,
            user=call.from_user,
            page=page,
            state=state,
            start=start,
            end=end,
        )

    elif type_data.startswith('task0-5'):
        _, start, end = type_data.split('+', 2)
        await view_tasks_int_callback_(
            call=call,
            page=page,
            state=state,
            first_d=start,
            second_d=end,
        )


@router.callback_query(F.data.startswith('gap_'))
async def gap_callback(call: types.CallbackQuery, state: FSMContext):
    # gap_<source>_<page>_<cli_name>
    _, src, page_str, cli_name = call.data.split("_", 3)
    page = int(page_str)

    handlers = {
        'cr+t0': create_task_0_cli_name_search,
        'cr+dr': create_daily_report_cli_name_search,
        'cf+t0': confirm_task_0_cli_name_search,
        'ed+t0': edit_task_cli_name_search,
    }
    handler = handlers.get(src)
    if handler:
        await handler(
            message=call.message,
            user=call.from_user,
            state=state,
            page=page,
            cli_name=cli_name
        )
