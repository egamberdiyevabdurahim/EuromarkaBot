from aiogram import types, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from buttons.base import main_menu_kb
from loader import User, _, Account

router = Router()


@router.message(CommandStart())
async def start_command(
        message: types.Message,
        state: FSMContext=FSMContext,
        user: types.User=None
):
    if not user:
        user = message.from_user

    try:
        await state.clear()

    except Exception:
        pass

    u = await User.get_data(
        chat_id=user.id,
        ex="role, account,"
    )
    if u:
        acc = await Account.get_data(idn=int(u.account))
        try:
            await message.edit_text(
                text=f"{acc.name}\n"+_("Hello, choose") + "👇",
                reply_markup=await main_menu_kb(u=u),
                parse_mode='HTML'
            )
        except Exception:
            await message.answer(
                text=f"{acc.name}\n"+_("Hello, choose") + "👇",
                reply_markup=await main_menu_kb(u=u),
                parse_mode='HTML'
            )

        if u is not None:
            await u.use()
