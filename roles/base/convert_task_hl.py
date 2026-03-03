from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import choosing_answerable_kb, confirmer_bt
from filters.role import RoleFilter
from loader import Task0, bot, User, Kontra, _, Account
from main import start_command
from states.base import ConvTaskSt
from utils.message_deleter import message_deleter
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('convert_task_'), RoleFilter([0, 1, 2, 3]))
async def convert_task_callback(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, ex='head,', ans=False)
    a, b, task_id, task_type = call.data.split("_")

    await state.update_data(task_id=task_id, task_type=task_type)

    if task_type == "task0":
        data = await Task0.get_data(idn=task_id)
        text = _("You can't convert this task")+" ❗️" if data.created_by == u.account else None
        await call.answer(text=text, show_alert=True if text else None)
        if text is None:
            try:
                await call.message.edit_text(
                    text=_("Choose answerable")+":",
                    reply_markup=await choosing_answerable_kb(u=u, reasoned_by=data.reasoned_by)
                )
            except Exception:
                await call.message.answer(
                    text=_("Choose answerable") + ":",
                    reply_markup=await choosing_answerable_kb(u=u, reasoned_by=data.reasoned_by)
                )
            await state.set_state(ConvTaskSt.employee)


@router.callback_query(ConvTaskSt.employee)
async def convert_task_0_answerable_tick(
        call: types.CallbackQuery | types.Message,
        state: FSMContext,
        employee=None
):
    u = await vld(o=call, u=call.from_user, ex='head,')
    if not employee:
        employee = call.data

    idn, data = employee.split("_")
    if idn == "send":
        await convert_task_0_answerable_confirm(
            call=call,
            state=state,
            employees=data.split("+")
        )

    elif idn == "all":
        dats = []
        if u.head is None:
            dats += await User.get_all(ex="AND role = 1")

            dats += await User.get_all(ex="AND role = 2")

            dats += await User.get_all(ex="AND role = 3")

        elif u.role == 1:
            dats += await User.get_all(ex="AND role = 2")

            dats += await User.get_all(ex="AND role = 3")

        elif u.role == 2:
            dats += await User.get_by_head(u.account)

        alls = []
        conflict = set()
        for i in dats:
            if i.account not in conflict:
                conflict.add(i.account)
                alls.append(i.idn)

        await convert_task_0_answerable_confirm(
            call=call,
            state=state,
            employees=alls
        )

    else:
        tick, ticks = data.split("-")
        dat = ticks.split("+")
        if tick == '0':
            dat.remove(str(idn))

        if tick == '1':
            dat.append(str(idn))

        try:
            dat.remove('')

        except Exception:
            pass

        await call.message.edit_text(
            text=_("Choose answerable") + ":",
            reply_markup=await choosing_answerable_kb(u=u, ticks=dat)
        )
        await state.set_state(ConvTaskSt.employee)


async def convert_task_0_answerable_confirm(call: types.CallbackQuery, state: FSMContext, employees=None):
    u = await vld(o=call, u=call.from_user)
    await state.update_data(employees=employees)

    answerable_names = ""
    for i in employees:
        user = await Account.get_data(idn=int(i))
        if len(answerable_names) == 0:
            answerable_names += f"{user.name}"

        else:
            answerable_names += f", {user.name}"

    await call.message.edit_text(
        text=_("Are your sure to send this task to these workers")+f": {answerable_names} ❓",
        reply_markup=await confirmer_bt(l=u.language)
    )
    await state.set_state(ConvTaskSt.confirm)


async def get_cli_name_by_data(cli_name):
    rea_by = await Kontra.get_data(idn=cli_name)
    return f"{rea_by.name}"


@router.callback_query(ConvTaskSt.confirm)
async def convert_task_0_answerable(
        call: types.CallbackQuery | types.Message,
        state: FSMContext
):
    u = await vld(o=call, u=call.from_user)
    data = await state.get_data()
    employees = data.get("employees")

    if call.data == "no":
        await call.message.edit_text(
            text=_("Choose answerable") + ":",
            reply_markup=await choosing_answerable_kb(u=u, ticks=employees)
        )
        await state.set_state(ConvTaskSt.employee)

    elif call.data == "yes":
        await message_deleter(
            u_id=call.from_user.id,
            message_id=call.message_id if isinstance(call, types.Message) else call.message.message_id
        )

        task_id, task_type = data['task_id'], data['task_type']
        task_data = await Task0.get_data(idn=task_id)
        for i in employees:
            await Task0.column_updater(
                idn=task_id,
                col_name='sec_boss' if u.role == 1 else 'thi_boss',
                data=u.account
            )
            await Task0.column_updater(idn=task_id, col_name='employee', data=i)
            await Task0.column_updater(
                idn=task_id,
                col_name='is_available_for',
                data=f"{task_data.is_available_for},{str(u.account)}"
            )
            await Task0.column_updater(
                idn=task_id,
                col_name='status',
                data=0
            )

            await call.message.answer(text=_("Employee has been set") + " ✅")

            async def get_cli_name_by_data(name):
                rea_by = await Kontra.get_data(idn=name)
                return f"{rea_by.name}"

            cli_name = ''
            if task_data.cli_name:
                cli_name = await get_cli_name_by_data(task_data.cli_name)

            users = await User.get_by_account(account=i)

            for user in users:
                notification_text = (
                        _("You have a new task", locale=user.language) + ":\n\n" +
                        "🔹 <b>" + _("Title", locale=user.language) + f"</b>: {task_data.name}\n" +
                        "📄 <b>" + _("Description", locale=user.language) + f"</b>: {task_data.description}\n" +
                        "👤 <b>" + _("Client", locale=user.language) + f"</b>: {cli_name} ({task_data.cli_phone_number})\n" +
                        "📍 <b>" + _("Location",
                                    locale=user.language) + f"</b>: {'✅' if task_data.cli_longitude else '❌'}\n" +
                        "⏳ <b>" + _("Deadline",
                                    locale=user.language) + f"</b>: {task_data.deadline or _('No deadline', locale=user.language)}"
                )
                await bot.send_message(
                    chat_id=user.chat_id,
                    text=notification_text,
                    parse_mode="HTML"
                )

            await state.clear()
            await start_command(
                message=call.message,
                state=state,
                user=call.from_user
            )
