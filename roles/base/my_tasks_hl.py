from aiogram import types, Router, F

from buttons.base import task0_data_kb
from filters.role import RoleFilter
from loader import Task0, Account, User, Kontra, _
from utils.validator import vld

router = Router()


async def get_employee_data(employee_id):
    emp = await Account.get_data(idn=employee_id)
    return f"{emp.name}"


async def get_creator_data(created_by_id):
    cr_by = await Account.get_data(idn=created_by_id)
    return f"{cr_by.name}"


async def get_reasoned_by_data(reasoned_by_id):
    if reasoned_by_id:
        rea_by_u = await User.get_by_idn(idn=reasoned_by_id, ex='account,')
        rea_by = await Account.get_data(idn=rea_by_u.account)
        return f"{rea_by.name}"
    return None


async def get_cli_name_by_data(cli_name):
    rea_by = await Kontra.get_data(idn=cli_name)
    return f"{rea_by.name}"


@router.callback_query(F.data.startswith('my_tasks_'), RoleFilter([1, 2, 3]))
async def my_tasks_callback(
        call: types.CallbackQuery,
        page: int = 1,
        page_size: int = 1
):
    u = await vld(o=call, u=call.from_user)

    tasks = await Task0.get_by_employee(emp=u.account, ex='AND status IN (0,2,4)')
    total_task = len(tasks)
    total_pages = (total_task + page_size - 1) // page_size

    start_index = (page - 1) * page_size
    end_index = min(start_index + page_size, total_task)
    current_tasks = tasks[start_index:end_index]

    text_data = f"-------------{page}/{total_pages}-------------\n"

    for counter, task in enumerate(current_tasks, start=end_index):
        emp_name = await get_employee_data(u.account)
        cr_by_name = await get_creator_data(task.created_by)
        rea_by_name = ''
        if task.reasoned_by:
            rea_by_name = await get_reasoned_by_data(task.reasoned_by)

        cli_name = ''
        if task.cli_name:
            cli_name = await get_cli_name_by_data(task.cli_name)

        status_text = ""
        if task.status == 2:
            status_text = " -- "+_("Out of deadline")+" ❌"
        elif task.status == 4:
            status_text = " -- "+_("Given up task")+" 🏳️"

        text_data += (f"<b>{counter}</b>){status_text}\n"
                      f"<b>"+_("Title")+f"</b>: {task.name}\n"
                      f"<b>"+_("Client")+f"</b>: {cli_name}\n"
                      f"<b>"+_("Phone number")+f"</b>: {task.cli_phone_number}\n"
                      f"<b>"+_("Deadline")+f"</b>: {task.deadline.strftime('%Y-%m-%d') if task.deadline else ''}\n"
                      f"<b>"+_("Location")+f"</b>: {'✅' if task.cli_longitude else '❌'}\n"
                      f"<b>"+_("More")+f"</b>: {task.description}\n"
                      f"<b>"+_("Employee")+f"</b>: {emp_name}\n"
                      f"<b>"+_("Created by")+f"</b>: {cr_by_name}\n"
                      f"<b>"+_("Created at") + f"</b>: {task.created_at.strftime('%Y-%m-%d %H:%M')}\n")

        if task.status == 4:
            text_data += (f"<b>"+_("Reason")+f"</b>: {task.reason}\n"
                          f"<b>"+_("Reasoned at")+f"</b>: {task.reasoned_at.strftime('%Y-%m-%d %H:%M') if task.reasoned_at else ''}\n"
                          f"<b>"+_("Reasoned by")+f"</b>: {rea_by_name}\n")

    try:
        await call.message.edit_text(
            text=text_data,
            parse_mode='HTML',
            reply_markup=await task0_data_kb(
                page=page,
                page_size=page_size,
                u=u,
                current_tasks=current_tasks,
                total_pages=total_pages
            )
        )
    except Exception:
        await call.message.answer(
            text=text_data,
            parse_mode='HTML',
            reply_markup=await task0_data_kb(
                page=page,
                page_size=page_size,
                u=u,
                current_tasks=current_tasks,
                total_pages=total_pages
            )
        )
