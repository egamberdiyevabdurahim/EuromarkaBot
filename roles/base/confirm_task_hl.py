import re

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove

from buttons.base import skip_kb, kontra_kb
from filters.role import RoleFilter
from loader import Task0, _, Task0Type, Kontra
from main import start_command
from states.base import ConfirmDataSt
from utils.message_deleter import message_deleter
from utils.skipper import skipper
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('confirm_task_'), RoleFilter([3]))
async def confirm_task_callback(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, ans=False, delete=True)
    a, b, idn, type_data = call.data.split("_")

    data = await Task0.get_data(idn=idn)
    if not data.confirmed:
        await state.update_data(idn=idn, type_data=type_data, name_idn=data.name_idn)
        t_data = await Task0Type.get_data(idn=data.name_idn)

        if t_data.ask_client:
            await call.message.answer(
                text=_("Enter client name to search") + " 🔎:",
                reply_markup=await skip_kb(l=u.language) if not t_data.req_client else ReplyKeyboardRemove()
            )
            await state.set_state(ConfirmDataSt.cli_name_search)

        elif t_data.ask_location:
            await call.message.answer(
                text=_("Send client location") + " 📍:",
                reply_markup=await skip_kb(l=u.language) if not t_data.req_location else ReplyKeyboardRemove()
            )
            await state.set_state(ConfirmDataSt.longitude)


@router.message(ConfirmDataSt.cli_name_search)
async def confirm_task_0_cli_name_search(
        message: types.Message,
        state: FSMContext,
        page_size: int = 10,
        page: int = 1,
        cli_name=None,
        user=None
):
    user = user or message.from_user
    u = await vld(o=message, u=user)
    if cli_name is None:
        cli_name = message.text

    st_data = await state.get_data()
    data = await Task0Type.get_data(st_data.get('name_idn'))
    if not await skipper(data=cli_name, req=data.req_client):
        if data.ask_location:
            try:
                await message.edit_text(
                    text=_("Send client location") + " 📍:",
                    reply_markup=await skip_kb(l=u.language) if not data.req_location else ReplyKeyboardRemove()
                )
            except Exception:
                await message.answer(
                    text=_("Send client location") + " 📍:",
                    reply_markup=await skip_kb(l=u.language) if not data.req_location else ReplyKeyboardRemove()
                )
            await state.set_state(ConfirmDataSt.longitude)
            return None

        else:
            idn = st_data.get('idn')
            # type_data = st_data.get('type_data')

            await Task0.column_updater(
                idn=idn,
                col_name='confirmed',
                data=True
            )

            await message.answer(
                text=_("Task confirmed") + " ✅",
                reply_markup=ReplyKeyboardRemove()
            )
            return await start_command(
                message=message,
                state=state,
                user=message.from_user
            )

    else:
        await state.update_data(cli_name_back=cli_name, page_back=page)

        clients = await Kontra.get_kontras_by_search(search_query=cli_name) or []

        start_index = (page - 1) * page_size
        end_index = start_index + page_size

        current_clients = clients[start_index:end_index]

        total_clients = len(clients)
        page_size = int(page_size)
        total_pages = (total_clients + page_size - 1) // page_size
        page = int(page)
        text_data = f"-------------{page}/{total_pages}-------------\n{cli_name} - " + _("Clients") + ":\n"

        counter = start_index
        for client in current_clients:
            counter += 1
            title = client['name']
            pattern = re.compile(re.escape(cli_name), re.IGNORECASE)
            highlighted_title = pattern.sub(r"<u><b>\g<0></b></u>", title)

            text_data += f"{counter}. {highlighted_title}\n"

        markup = await kontra_kb(
            text=cli_name,
            page=page,
            page_size=page_size,
            current_clients=current_clients,
            total_pages=total_pages,
            start_index=start_index,
            l=u.language,
            from_no='cf+t0'
        )

        try:
            await message.edit_text(
                text=text_data,
                reply_markup=markup,
                parse_mode='HTML')

        except Exception:
            await message.answer(
                text=text_data,
                reply_markup=markup,
                parse_mode='HTML')

        await state.set_state(ConfirmDataSt.cli_name_search_res)
        return None


@router.message(ConfirmDataSt.cli_name_search_res)
async def confirm_task_0_research(
        mess: types.Message,
        state: FSMContext
):
    await vld(o=mess, u=mess.from_user, delete_ex=True)
    await confirm_task_0_cli_name_search(
        message=mess,
        user=mess.from_user,
        state=state,
        cli_name=mess.text.strip()
    )


@router.callback_query(ConfirmDataSt.cli_name_search_res)
async def confirm_task_0_cli_name_search_res(call: types.CallbackQuery, state: FSMContext, dt=None):
    u = await vld(o=call, u=call.from_user)
    st_data = await state.get_data()
    # d = f"gap-cr+t0_{st_data.get('page_back')}_{st_data.get('cli_name_back')}"

    if dt is None:
        dt = call.data

    if '_' in str(dt):
        typed = dt.split("_")[0]
        page = int(dt.split("_")[1])
        data = dt.split("_")[2]

        if typed == "gap":
            await confirm_task_0_cli_name_search(
                message=call.message,
                user=call.from_user,
                state=state,
                page=page,
                cli_name=data
            )
            return None
        return None

    else:
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await state.update_data(cli_name=dt)
        client_data = await Kontra.get_data(idn=dt)

        data = await Task0Type.get_data(st_data.get('name_idn'))
        await state.update_data(cli_phone_number=client_data.tel)
        if data.ask_location:
            try:
                await call.message.edit_text(
                    text=_("Send client location") + " 📍:",
                    reply_markup=await skip_kb(l=u.language) if not data.req_location else ReplyKeyboardRemove()
                )
            except Exception:
                await call.message.answer(
                    text=_("Send client location") + " 📍:",
                    reply_markup=await skip_kb(l=u.language) if not data.req_location else ReplyKeyboardRemove()
                )
            await state.set_state(ConfirmDataSt.longitude)
            return None

        else:
            idn = st_data.get('idn')
            # type_data = st_data.get('type_data')

            await Task0.column_updater(
                idn=idn,
                col_name='cli_name',
                data=client_data.idn
            )
            await Task0.column_updater(
                idn=idn,
                col_name='cli_phone_number',
                data=client_data.tel
            )
            await Task0.column_updater(
                idn=idn,
                col_name='confirmed',
                data=True
            )

            await call.message.answer(
                text=_("Task confirmed") + " ✅",
                reply_markup=ReplyKeyboardRemove()
            )
            return await start_command(
                message=call.message,
                state=state,
                user=call.from_user
            )


@router.message(ConfirmDataSt.longitude)
async def location_handler(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)
    st_data = await state.get_data()
    data = await Task0.get_data(idn=st_data.get('idn'))
    t_data = await Task0Type.get_data(idn=data.name_idn)
    idn = st_data.get('idn')
    cli_longitude, cli_latitude = None, None
    if not await skipper(data=message.text, req=t_data.req_location) and not t_data.req_location:
        await state.update_data(cli_longitude=None)
        await state.update_data(cli_latitude=None)

    else:
        if message.location:
            cli_longitude = message.location.longitude
            cli_latitude = message.location.latitude

        elif t_data.req_location:
            await message.answer(
                text=_("Location is required")+" ❗️"
            )
            await state.clear()
            return await start_command(
                message=message,
                state=state,
                user=message.from_user
            )

    # type_data = st_data.get('type_data')
    cli_name = st_data.get('cli_name')
    cli_phone_number = st_data.get('cli_phone_number')
    if cli_longitude:
        await Task0.column_updater(
            idn=idn,
            col_name='cli_longitude',
            data=cli_longitude
        )
        await Task0.column_updater(
            idn=idn,
            col_name='cli_latitude',
            data=cli_latitude
        )
    await Task0.column_updater(
        idn=idn,
        col_name='confirmed',
        data=True
    )
    await Task0.column_updater(
        idn=idn,
        col_name='cli_name',
        data=cli_name
    )
    await Task0.column_updater(
        idn=idn,
        col_name='cli_phone_number',
        data=cli_phone_number
    )
    await message.answer(
        text=_("Task confirmed") + " ✅",
        reply_markup=ReplyKeyboardRemove()
    )
    await start_command(
        message=message,
        state=state,
        user=message.from_user
    )
    return None
