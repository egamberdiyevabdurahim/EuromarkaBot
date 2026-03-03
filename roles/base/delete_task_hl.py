from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import confirmer_bt
from filters.role import RoleFilter
from loader import Task0, _
from main import start_command
from states.base import DlTaskSt
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('delete_task_'), RoleFilter([0,1,2]))
async def delete_task_callback(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    a, b, idn = call.data.split("_")

    await state.update_data(idn=idn)
    await call.message.edit_text(
        text=_("Are you sure to delete this task")+" ⁉️",
        reply_markup=await confirmer_bt(l=u.language)
    )
    await state.set_state(DlTaskSt.confirm)


@router.callback_query(DlTaskSt.confirm)
async def delete_task_confirm_handler(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    st_data = await state.get_data()

    idn = st_data.get("idn")
    if call.data == "no":
        await call.message.answer(
            text=_("Deletion is cancelled")+" ❗️"
        )

    elif call.data == "yes":
        await Task0.delete(
            idn=idn,
            del_by=u.account
        )
        await call.message.answer(
            text=_("Task deleted successfully")+" ✅"
        )

    await state.clear()
    await start_command(
        message=call.message,
        state=state,
        user=call.from_user
    )
