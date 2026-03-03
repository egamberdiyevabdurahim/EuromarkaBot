from datetime import datetime

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove

from buttons.base import skip_kb
from filters.role import RoleFilter
from loader import Task0, _, Task0Type, Account, User, bot
from main import start_command
from roles.base.view_tasks_hl import view_tasks_callback
from states.base import FinTaskSt
from utils.message_deleter import message_deleter
from utils.skipper import skipper
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('finish_task_'), RoleFilter([1, 2, 3]))
async def finish_task_callback(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, ans=False)
    a, b, idn, type_data = call.data.split("_")

    data = await Task0.get_data(idn=idn)
    if not data.confirmed and u.role == 3:
        await call.answer(text=_("First confirm data")+" ‼️", show_alert=True)

    else:
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await state.update_data(idn=idn, type_data=type_data)
        t_data = await Task0Type.get_data(idn=data.name_idn)

        if t_data.ask_problem:
            await call.message.answer(
                text=_("Write problems")+":",
                reply_markup=await skip_kb(l=u.language) if not t_data.req_problem else ReplyKeyboardRemove()
            )
            await state.set_state(FinTaskSt.problem)

        elif t_data.ask_offer:
            await call.message.answer(
                text=_("Write offers") + ":",
                reply_markup=await skip_kb(l=u.language) if not t_data.req_offer else ReplyKeyboardRemove()
            )
            await state.set_state(FinTaskSt.offer)

        else:
            await call.message.answer(
                text=_("Write note") + ":",
                reply_markup=ReplyKeyboardRemove()
            )
            await state.set_state(FinTaskSt.note)


@router.message(FinTaskSt.problem)
async def problem_handler(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    problem = await skipper(message.text)

    await state.update_data(problem=problem)
    st_data = await state.get_data()
    t_data = await Task0Type.get_data(idn=st_data.get('idn'))

    if t_data.ask_offer:
        await message.answer(
            text=_("Write offers")+":",
            reply_markup=await skip_kb(l=u.language) if not t_data.req_offer else ReplyKeyboardRemove()
        )
        await state.set_state(FinTaskSt.offer)

    else:
        await message.answer(
            text=_("Write note") + ":",
            reply_markup=ReplyKeyboardRemove()
        )
        await state.set_state(FinTaskSt.note)


@router.message(FinTaskSt.offer)
async def offer_handler(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)
    offer = await skipper(message.text)

    await state.update_data(offer=offer)
    await message.answer(text=_("Write note")+":", reply_markup=ReplyKeyboardRemove())
    await state.set_state(FinTaskSt.note)


@router.message(FinTaskSt.note)
async def note_handler(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    note = message.text.strip()

    state_data = await state.get_data()
    idn = state_data.get('idn')
    type_data = state_data.get('type_data')
    problem = state_data.get('problem')
    offer = state_data.get('offer')

    if not idn or not type_data:
        await message.answer("❌ "+_("Error")+": "+_("Task ID or type is missing")+"!")
        return

    data = await Task0.get_data(idn=idn)
    if not data:
        await message.answer("❌ "+_("Error")+": ")+_("Task not found")+"!"
        return

    update_fields = {
        'finish_problem': problem,
        'finish_offer': offer,
        'finish_note': note,
        'finished_at': datetime.now(),
        'status': 3 if data.sms_sent == 1 else 1
    }

    for col, value in update_fields.items():
        await Task0.column_updater(idn=idn, col_name=col, data=value)

    notify_acc = await Account.get_data(idn=data.created_by)
    notify_users = await User.get_all(ex=f"AND account={notify_acc.idn}")

    acc = await Account.get_data(idn=u.account)

    if notify_users:
        for user in notify_users:
            await bot.send_message(text=f"{acc.name} - "+_("has successfully completed task")+" ✅",
                                   chat_id=user.chat_id)
            await view_tasks_callback(
                call=message,
                idn=(data.idn, user.chat_id)
            )

    await message.answer(text=_("Task completed")+" ✅")
    await start_command(
        message=message,
        state=state,
        user=message.from_user
    )
