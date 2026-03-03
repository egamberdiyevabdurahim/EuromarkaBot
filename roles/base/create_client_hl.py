from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext

from buttons.base import back_bt, vilayet_kb
from filters.role import RoleFilter
from main import start_command
from states.base import CrClientSt
from utils.validator import vld
from loader import _, Account, Kontra

router = Router()


@router.callback_query(F.data == "kontra", RoleFilter([0,1,2,3]))
async def create_client(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    await call.message.edit_text(
            text=_("Enter new client name") + "(" + _("Name") + " " + _("Surname") + ") ✏️:",
            reply_markup=await back_bt(l=u.language)
        )
    await state.set_state(CrClientSt.name_cli)


@router.message(CrClientSt.name_cli)
async def create_client_name_cli(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user, delete=True)
    name_cli = message.text
    await state.update_data(name_cli=name_cli)
    await message.answer(
        text=_("Enter new client phone number")+"(+998123456789) 📞:"
    )
    await state.set_state(CrClientSt.tel)


@router.message(CrClientSt.tel)
async def create_client_tel(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)
    tel = message.text
    await state.update_data(tel=tel)
    await message.answer(
        text=_("Choose region")+" 🌍:",
        reply_markup=await vilayet_kb()
    )
    await state.set_state(CrClientSt.vilayet)


@router.callback_query(CrClientSt.vilayet)
async def create_client_vilayet(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)
    vilayet, vilayet_name = call.data.split('_')
    await state.update_data(vilayet=vilayet, vilayet_name=vilayet_name)
    await call.message.answer(
        text=_("Enter address")+" 📍:"
    )
    await state.set_state(CrClientSt.unvan)


@router.message(CrClientSt.unvan)
async def create_client_unvan(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    unvan = message.text
    st_data = await state.get_data()
    name_cli = st_data.get('name_cli')
    tel = st_data.get('tel')
    vilayet = st_data.get('vilayet')
    vilayet_name = st_data.get('vilayet_name')

    acc = await Account.get_data(idn=u.account)

    await Kontra.create(
        name=name_cli,
        unvan=unvan,
        tel=tel,
        vilayet=vilayet,
        vilayet_name=vilayet_name,
        created_by=acc.name,
        r_u=True
    )

    await message.answer(
        text=_("Client created")+" ✅"
    )
    await start_command(
        message=message,
        state=state,
        user=message.from_user
    )
