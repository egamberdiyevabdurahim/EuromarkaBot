from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import confirmer_bt
from filters.role import RoleFilter
from loader import _, User
from main import start_command
from states.base import LogoutSt
from utils.validator import vld

router = Router()


@router.callback_query(F.data == 'logout', RoleFilter([0,1,2,3]))
async def logout_callback(obj: types.CallbackQuery, state: FSMContext):
    u = await vld(o=obj, u=obj.from_user)

    await obj.message.edit_text(
        text=_("Are your sure to logout")+" ⁉️",
        reply_markup=await confirmer_bt(l=u.language)
    )
    await state.set_state(LogoutSt.confirm)


@router.callback_query(LogoutSt.confirm)
async def logout_callback2(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)

    if call.data == "no":
        await call.message.answer(
            text=_("Logging out cancelled")+" ❗️"
        )
        await state.clear()
        await start_command(
            message=call.message,
            state=state,
            user=call.from_user
        )

    elif call.data == "yes":
        await User.logout(chat_id=call.from_user.id)

        await call.message.answer(
            _("Logout successfully to re-login enter /reg")+" ‼️"
        )
