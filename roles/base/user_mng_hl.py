from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import choosing_answerable2_kb
from filters.role import RoleFilter
from loader import Account, _
from main import start_command
from states.base import CrUserSt, AddAccessSt
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('create_user_'), RoleFilter([0,1,2]))
async def create_user_callback(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, ex="account,", delete=True)
    type_of = call.data.split("_")[-1]
    await state.update_data(type_of=type_of)

    if (u.role == 2 or type_of == "right-hand" or
            (u.role == 1 and type_of == 'right-hands-hand')):
        await state.update_data(head=u.account)
        await call.message.answer(text="Enter username ✏️:")
        await state.set_state(CrUserSt.username)

    else:
        roles = [2]

        try:
            await call.message.edit_text(
                text=_("Choose manager")+":",
                reply_markup=await choosing_answerable2_kb(u=u, roles=roles)
            )

        except Exception:
            await call.message.answer(
                text=_("Choose manager") + ":",
                reply_markup=await choosing_answerable2_kb(u=u, roles=roles)
            )
        await state.set_state(CrUserSt.head)


@router.callback_query(CrUserSt.head)
async def create_user_head(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)
    head = call.data

    await call.message.answer(text=_("Enter username")+" ✏️:")
    await state.update_data(head=head)
    await state.set_state(CrUserSt.username)


@router.message(CrUserSt.username)
async def create_user_username(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)

    username = message.text
    await state.update_data(username=username)

    await message.answer(text=_("Enter password")+" 🔐:")
    await state.set_state(CrUserSt.password)


@router.message(CrUserSt.password)
async def create_user_password(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)

    password = message.text

    st_data = await state.get_data()
    username = st_data.get("username")
    type_of = st_data.get("type_of")
    head = st_data.get("head")

    data = await Account.get_all(ex=f"AND name='{username}'")

    if len(data) < 1:
        await message.answer(text=_("User not found")+" ‼️")
        await state.clear()
        return

    role = None
    if type_of == "right-hand":
        role = 1

    elif type_of == "right-hands-hand":
        role = 2

    elif type_of == "employee":
        role = 3

    await Account.create(
        head=head,
        role=role,
        created_by=u.idn,
        idn=data[0].idn,
        password=password,
        thread_id=None
    )

    await message.answer(text=_("User created successfully")+"✅\n"+
                              _("User must /reg on the bot"))
    await state.clear()
    ms_t_d = await message.answer(text='/start')
    await ms_t_d.delete()


@router.callback_query(F.data=='add_access', RoleFilter([0,1,2]))
async def add_access_callback(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)

    await call.message.answer(text=_("Enter user's username")+" ✏️:")
    await state.set_state(AddAccessSt.username)


@router.message(AddAccessSt.username)
async def add_access_username(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)
    username = message.text

    data = await Account.get_all(
        ex=f"AND name = '{username}'"
    )
    if len(data) == 0:
        await message.answer(text=_("User not found")+" ‼️")
        return await state.clear()

    await Account.column_updater(
        idn=data[0].idn,
        col_name='total_accepted',
        data=data[0].total_accepted+1
    )
    await message.answer(text=_("Access granted successfully")+" ✅")
    await state.clear()
    await start_command(
        message=message,
        state=state,
        user=message.from_user
    )