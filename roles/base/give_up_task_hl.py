from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from filters.role import RoleFilter
from loader import Task0, bot, Account, User, _
from main import start_command
from states.base import GiveUpTaskSt
from utils.additions import tas_t
from utils.message_deleter import message_deleter
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('give-up_task_'), RoleFilter([3]))
async def give_up_task_callback(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, ans=False)

    parts = call.data.split("_", maxsplit=3)
    a, b, idn, type_data = parts

    data = await Task0.get_data(idn=idn)
    text = _("You can't give-up this task") + " ‼️" if data.created_by == u.account else None
    await call.answer(text=text, show_alert=True if text else None)

    if text is None:
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await state.update_data(idn=idn, type_data=type_data)
        await call.message.answer(text="✍️ "+_("Write the reason for giving up the task")+":")
        await state.set_state(GiveUpTaskSt.reason)


@router.message(GiveUpTaskSt.reason)
async def reason_handler(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user, ex='first_name, last_name,')
    reason = message.text.strip()

    st_data = await state.get_data()
    idn, type_data = st_data['idn'], st_data['type_data']

    if type_data == "task0":
        data = await Task0.get_data(idn=idn)

        notify_to = data.created_by
        emp = data.created_by
        cleaner = ('created_by', data.created_by)

        if data.thi_boss:
            notify_to = data.thi_boss
            emp = data.thi_boss
            cleaner = ('thi_boss', None)

        elif data.sec_boss:
            notify_to = data.sec_boss
            emp = data.sec_boss
            cleaner = ('sec_boss', None)

        updates = {
            "reason": reason,
            "reasoned_by": u.account,
            "reasoned_at": tas_t(),
            "status": 4,
            "employee": emp,
            cleaner[0]: cleaner[1]
        }

        for col, value in updates.items():
            await Task0.column_updater(idn=idn, col_name=col, data=value)

        notify_acc = await Account.get_data(idn=notify_to)
        notify_users = await User.get_all(ex=f"AND account={notify_acc.idn}")

        acc = await Account.get_data(idn=u.account)

        if notify_users:
            for user in notify_users:
                text = (
                    f"🔕 <b>" + _("Task was given up", locale=user.language) + ".</b>\n"+
                    f"🔹 <b>" + _("Title", locale=user.language) + f"</b>: {data.name}\n"+
                    f"📄 <b>" + _("Description", locale=user.language) + f"</b>: {data.description}\n"+
                    f"👤 <b>" + _("By", locale=user.language) + f"</b>: {acc.name}\n"+
                    f"📄 <b>" + _("Reason", locale=user.language) + f"</b>: {reason[:300]}{'...' if len(reason) > 300 else ''}"
                )
                await bot.send_message(chat_id=user.chat_id, text=text, parse_mode='HTML')

    await message.answer(text="✅ "+_("You have successfully given up the task")+".")
    await state.clear()
    await start_command(
        message=message,
        state=state,
        user=message.from_user
    )
