from datetime import datetime, timedelta, time
from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import task0_data_kb2, task0_data_kb3, view_task_interval_kb, task0_data_kb5
from filters.role import RoleFilter
from loader import Task0, User, Account, Kontra, _, bot
from states.base import ViewTasksIntSt
from utils.additions import tas_t
from utils.message_deleter import message_deleter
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
        if rea_by_u:
            rea_by = await Account.get_data(idn=rea_by_u.account)
            return f"{rea_by.name}"
    return None

async def get_cli_name_by_data(cli_name):
    rea_by = await Kontra.get_data(idn=cli_name)
    return f"{rea_by.name}"


async def format_task_text(tasks, page, page_size):
    total_task = len(tasks)
    total_pages = (total_task + page_size - 1) // page_size
    text_data = f"-------------{page}/{total_pages}-------------\n"

    start_index = (page - 1) * page_size
    end_index = start_index + page_size
    current_tasks = tasks[start_index:end_index]

    counter = end_index
    for task in current_tasks:
        status_dict = {
            0: _("In progress")+" ♻️",
            1: _("Completed")+" ✅",
            2: _("Out of deadline")+" ❌",
            3: _("Out of deadline")+" - "+_("Finished")+" ✅",
            4: _("Given up task")+" 🏳️"
        }
        status = status_dict.get(task.status, '')

        emp_name = await get_employee_data(task.employee)
        cr_by_name = await get_creator_data(task.created_by)
        rea_by_name = ''
        if task.reasoned_by:
            rea_by_name = await get_reasoned_by_data(task.reasoned_by)

        cli_name = ''
        if task.cli_name:
            cli_name = await get_cli_name_by_data(task.cli_name)

        text_data += (f"<b>{counter}</b>) -- <b>{status}</b>\n"
                      f"<b>"+_("Title")+f"</b>: {task.name}\n"
                      f"<b>"+_("Client")+f"</b>: {cli_name}\n"
                      f"<b>"+_("Phone number")+f"</b>: {task.cli_phone_number}\n"
                      f"<b>"+_("Deadline")+f"</b>: {task.deadline.strftime('%Y-%m-%d') if task.deadline else ''}\n"
                      f"<b>"+_("Location")+f"</b>: {'✅' if task.cli_latitude else '❌'}\n"
                      f"<b>"+_("More")+f"</b>: {task.description}\n"
                      f"<b>"+_("Employee")+f"</b>: {emp_name}\n"
                      f"<b>"+_("Created by")+f"</b>: {cr_by_name}\n"
                      f"<b>"+_("Created at")+f"</b>: {task.created_at.strftime('%Y-%m-%d %H:%M')}\n")
        if task.status == 4:
            text_data += (f"<b>"+_("Reason")+f"</b>: {task.reason}\n"
                          f"<b>"+_("Reasoned at")+f"</b>: {task.reasoned_at.strftime('%Y-%m-%d %H:%M') if task.reasoned_at else ''}\n"
                          f"<b>"+_("Reasoned by")+f"</b>: {rea_by_name}\n")

        if task.status in (1, 3):
            text_data += (f"<b>"+_("Finish offers")+f"</b>: {task.finish_offer or ''}\n"
                          f"<b>"+_("Finish problems")+f"</b>: {task.finish_problem or ''}\n"
                          f"<b>"+_("Finish note")+f"</b>: {task.finish_note or ''}\n")
        counter -= 1

    return text_data, current_tasks, total_pages

async def parse_date(message, state, key):
    try:
        date_dt = datetime.strptime(message.text, '%Y-%m-%d')
        if key == 'first_int':
            date_dt += timedelta(hours=0, minutes=0, seconds=0)
        else:
            date_dt += timedelta(hours=23, minutes=59, seconds=59)
        await state.update_data({key: date_dt})
        return date_dt
    except ValueError:
        await message.answer("❌ "+_("Invalid date format. Please enter date in the format")+" 'YYYY-MM-DD'.")
        await state.clear()
        return None

@router.callback_query(F.data.startswith('view_tasks_'), RoleFilter([0,1,2,4]))
async def view_tasks_callback(call: types.CallbackQuery | types.Message, page=1, page_size=1, idn=None):
    u = await vld(o=call, u=call.from_user, ex='head,')
    if not idn:
        tasks = await Task0.get_all() if u.head is None or u.role == 1 else \
                await Task0.get_by_allowed(allowed_idn=u.account)

    else:
        tasks = await Task0.get_all(ex=f"AND idn={idn[0]}")

    text_data, current_tasks, total_pages = await format_task_text(
        tasks=tasks,
        page=int(page),
        page_size=int(page_size)
    )

    markup = await task0_data_kb2(
        page=page,
        page_size=page_size,
        u=u,
        current_tasks=current_tasks,
        total_pages=total_pages
    )
    if not idn:
        try:
            await call.message.edit_text(text=text_data, parse_mode='HTML',
                                         reply_markup=markup)
        except Exception:
            await call.message.answer(text=text_data, parse_mode='HTML',
                                      reply_markup=markup)

    else:
        await bot.send_message(
            text=text_data,
            parse_mode='HTML',
            reply_markup=markup,
            chat_id=idn[-1]
        )


@router.callback_query(F.data == 'view_tasks-int', RoleFilter([0,1,2,4]))
async def view_tasks_int_callback(call: types.CallbackQuery):
    u = await vld(o=call, u=call.from_user)
    await call.message.edit_text(_("Choose")+":", reply_markup=await view_task_interval_kb(l=u.language))


@router.callback_query(F.data.startswith('view_tasks-int+'), RoleFilter([0,1,2,4]))
async def view_tasks_int_callback_(
        call: types.CallbackQuery,
        state: FSMContext,
        page=1,
        page_size=1,
        first_d=None,
        second_d=None
):
    u = await vld(o=call, u=call.from_user)
    type_data = call.data.split("+")[1]
    today = tas_t().today().date()

    if not first_d:
        if type_data == 'manual':
            await message_deleter(u_id=call.from_user, message_id=call.message.message_id)
            await call.message.answer(_("Enter start date")+" (YYYY-MM-DD) 📅:")
            await state.set_state(ViewTasksIntSt.first_int)

        elif type_data == 'today':
            first_d = datetime.combine(today, time.min)
            second_d = datetime.combine(today, time(23, 59, 59))

        elif type_data == 'yesterday':
            first_d = datetime.combine(today - timedelta(days=1), time.min)
            second_d = datetime.combine(today - timedelta(days=1), time(23, 59, 59))

        elif type_data == 'week':
            first_d = datetime.combine(today - timedelta(weeks=1), time.min)
            second_d = datetime.combine(today, time(23, 59, 59))

        elif type_data == 'month':
            first_d = datetime.combine(today - timedelta(days=30), time.min)
            second_d = datetime.combine(today, time(23, 59, 59))

        elif type_data == 'year':
            first_d = datetime.combine(today - timedelta(days=365), time.min)
            second_d = datetime.combine(today, time(23, 59, 59))

    if first_d and second_d:
        tasks = await Task0.get_all(start_date=first_d, end_date=second_d) if u.head is None or u.role == 1 else \
                await Task0.get_by_allowed(allowed_idn=u.account, start_date=first_d, end_date=second_d)

        text_data, current_tasks, total_pages = await format_task_text(
            tasks=tasks,
            page=page,
            page_size=page_size
        )

        markup = await task0_data_kb5(
            page=page,
            page_size=page_size,
            u=u,
            current_tasks=current_tasks,
            total_pages=total_pages,
            start=first_d,
            end=second_d
        )
        try:
            await call.message.edit_text(text=text_data, parse_mode='HTML',
                                         reply_markup=markup)

        except Exception:
            await call.message.answer(text=text_data, parse_mode='HTML',
                                      reply_markup=markup)



@router.message(ViewTasksIntSt.first_int)
async def first_interval_handler(message: types.Message, state: FSMContext):
    first_int_dt = await parse_date(message=message, state=state, key='first_int')
    if first_int_dt:
        await message.answer(_("Enter end date")+" (YYYY-MM-DD) 📅:")
        await state.set_state(ViewTasksIntSt.second_int)

@router.message(ViewTasksIntSt.second_int)
async def second_interval_handler(message: types.Message, state: FSMContext, user=None, page=1, page_size=1, start=None, end=None):
    user = user or message.from_user
    u = await vld(o=message, u=user, ex='head,')

    if not start:
        second_int_dt = await parse_date(message=message, state=state, key='second_int')
        if not second_int_dt:
            return
        st_data = await state.get_data()
        first_int_dt = st_data.get('first_int')
    else:
        first_int_dt, second_int_dt = start, end

    tasks = await Task0.get_all(start_date=first_int_dt, end_date=second_int_dt) if u.head is None or u.role == 1 else \
            await Task0.get_by_allowed(allowed_idn=u.account, start_date=first_int_dt, end_date=second_int_dt)

    text_data, current_tasks, total_pages = await format_task_text(
        tasks=tasks,
        page=int(page),
        page_size=int(page_size)
    )

    markup = await task0_data_kb3(
        page=page,
        page_size=page_size,
        u=u,
        current_tasks=current_tasks,
        total_pages=total_pages,
        start=first_int_dt,
        end=second_int_dt
    )
    try:
        await message.edit_text(text=text_data, parse_mode='HTML', reply_markup=markup)
    except Exception:
        await message.answer(text=text_data, parse_mode='HTML', reply_markup=markup)
