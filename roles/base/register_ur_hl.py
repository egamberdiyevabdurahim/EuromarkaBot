from aiogram import types, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from filters.role import RoleFilter
from loader import Account, User, _
from roles.base.change_language_hl import change_language_start
from states.base import RegisterSt

router = Router()


@router.message(Command('reg'), RoleFilter([99]))
async def register_command(message: types.Message, state: FSMContext):
    await message.answer(text=_("Enter username", locale=message.from_user.language_code)+" ✏️:")
    await state.set_state(RegisterSt.username)


@router.message(RegisterSt.username)
async def reg_username(message: types.Message, state: FSMContext):
    username = message.text.strip()

    await state.update_data(username=username)
    await message.answer(text=_("Enter password", locale=message.from_user.language_code)+" 🔐:")
    await state.set_state(RegisterSt.password)


@router.message(RegisterSt.password)
async def reg_password(message: types.Message, state: FSMContext):
    password = message.text.strip()

    s_data = await state.get_data()
    username = s_data.get('username')

    try:
        data = await Account.get_all(ex=f"AND name = '{username}'")

        if data is None or len(data) < 1:
            await message.answer(text=_("Username not found", locale=message.from_user.language_code)+" ❗️")
            await state.clear()
            return

        account = data[0]

        if account.password != password:
            await message.answer(text=_("Username or password incorrect", locale=message.from_user.language_code)+" ❗️")
            await state.clear()
            return

        expired = account.expired or 0
        total_accepted = account.total_accepted or 1
        if expired == total_accepted:
            await message.answer(text=_("Limit reached", locale=message.from_user.language_code)+" ❗️")
            await state.clear()
            return

        user = await User.get_data(chat_id=message.from_user.id)
        if not user:
            await User.create(
                account=account.idn,
                head=int(account.head) if account.head else account.head,
                chat_id=message.from_user.id,
                tg_username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name,
                role=account.role
            )

            await Account.column_updater(
                idn=account.idn,
                col_name='expired',
                data=expired + 1
            )

        else:
            await user.column_updater(
                chat_id=message.from_user.id,
                col_name="is_logout",
                data=0
            )

        await state.clear()
        await change_language_start(
            call=message,
            state=state
        )

    except Exception as e:
        await message.answer(text="⚠️ "+_("An error occurred", locale=message.from_user.language_code)+f": {e}")
        await state.clear()
