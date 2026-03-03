import re
from datetime import datetime, timedelta

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove

from buttons.base import skip_kb, kontra_kb, back_skip_bt
from filters.role import RoleFilter
from loader import Task0, Task0Type, Kontra, _
from main import start_command
from states.base import EdTaskSt
from utils.skipper import skipper
from utils.validator import vld

router = Router()


@router.callback_query(F.data.startswith('edit_task_'), RoleFilter([0,1,2]))
async def edit_task(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, delete=True)
    a, b, idn = call.data.split("_")

    data = await Task0.get_data(idn=idn)
    t_data = await Task0Type.get_data(idn=data.name_idn)
    await state.update_data(idn=idn, name_idn=t_data.idn)
    if t_data.ask_client or t_data.ask_deadline:
        if t_data.ask_client:
            await call.message.answer(
                text=_("Enter client name to search") + " " + _("or skip") + " 🔎:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.cli_name_search)

        elif t_data.ask_location:
            await call.message.answer(
                text=_("Send new location") + " " + _("or skip") + " 📍:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.cli_longitude)

        elif t_data.ask_deadline:
            await call.message.answer(
                text=_("Enter new deadline") + " " + _("or skip") + " (YYYY-MM-DD) ⏳:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.deadline)

        else:
            await call.message.answer(
                text=_("Enter new note") + " " + _("or skip") + " 📃:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.note)


@router.message(EdTaskSt.cli_name_search)
async def edit_task_cli_name_search(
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
        cli_name = await skipper(data=message.text)

    if cli_name:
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
            from_no='ed+t0'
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

        await state.set_state(EdTaskSt.cli_name_search_res)

    else:
        st_data = await state.get_data()
        data = await Task0Type.get_data(st_data.get('name_idn'))
        if data.ask_location:
            await message.answer(
                text=_("Send new location") + " " + _("or skip") + " 📍:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.cli_longitude)

        elif data.ask_deadline:
            await message.answer(
                text=_("Enter new deadline") + " " + _("or skip") + " (YYYY-MM-DD) ⏳:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.deadline)

        else:
            await message.answer(
                text=_("Enter new note") + " " + _("or skip") + " 📃:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.note)


@router.message(EdTaskSt.cli_name_search_res)
async def edit_task_research(
        mess: types.Message,
        state: FSMContext
):
    await vld(o=mess, u=mess.from_user, delete_ex=True)
    await edit_task_cli_name_search(
        message=mess,
        user=mess.from_user,
        state=state,
        cli_name=mess.text.strip()
    )


@router.callback_query(EdTaskSt.cli_name_search_res)
async def edit_task_cli_name_search_res(call: types.CallbackQuery, state: FSMContext, dt=None):
    u = await vld(o=call, u=call.from_user)
    st_data = await state.get_data()
    d = f"gap-ed+t0_{st_data.get('page_back')}_{st_data.get('cli_name_back')}"

    if dt is None:
        dt = call.data

    if '_' in str(dt):
        typed = dt.split("_")[0]
        page = int(dt.split("_")[1])
        data = dt.split("_")[2]

        if typed == "gap":
            await edit_task_cli_name_search(
                message=call.message,
                user=call.from_user,
                state=state,
                page=page,
                cli_name=data
            )

    else:
        await state.update_data(cli_name=dt)
        client_data = await Kontra.get_data(idn=dt)

        data = await Task0Type.get_data(st_data.get('name_idn'))
        await state.update_data(cli_phone_number=client_data.tel)
        if data.ask_location:
            await call.message.answer(
                text=_("Send new location") + " " + _("or skip") + " 📍:",
                reply_markup=await back_skip_bt(l=u.language, d=d)
            )
            await state.set_state(EdTaskSt.cli_longitude)

        elif data.ask_deadline:
            await call.message.answer(
                text=_("Enter new deadline") + " " + _("or skip") + " (YYYY-MM-DD) ⏳:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.deadline)

        else:
            await call.message.answer(
                text=_("Enter new note") + " " + _("or skip") + " 📃:",
                reply_markup=await skip_kb(l=u.language)
            )
            await state.set_state(EdTaskSt.note)


@router.callback_query(EdTaskSt.cli_longitude)
async def edit_task_cli_longitude_skip(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    st_data = await state.get_data()
    await state.update_data(cli_longitude=None, cli_latitude=None)
    data = await Task0Type.get_data(st_data.get('name_idn'))
    if data.ask_deadline:
        await call.message.answer(
            text=_("Enter new deadline") + " " + _("or skip") + " (YYYY-MM-DD) ⏳:",
            reply_markup=await skip_kb(l=u.language)
        )
        await state.set_state(EdTaskSt.deadline)

    else:
        await call.message.answer(
            text=_("Enter new note") + " " + _("or skip") + " 📃:",
            reply_markup=await skip_kb(l=u.language)
        )
        await state.set_state(EdTaskSt.note)


@router.message(EdTaskSt.cli_longitude)
async def edit_task_cli_location(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    if await skipper(data=message.text):
        await state.update_data(cli_longitude=None)
        await state.update_data(cli_latitude=None)

    else:
        cli_longitude, cli_latitude = None, None
        if message.location:
            cli_longitude = message.location.longitude
            cli_latitude = message.location.latitude
        await state.update_data(cli_longitude=cli_longitude)
        await state.update_data(cli_latitude=cli_latitude)

    st_data = await state.get_data()
    data = await Task0Type.get_data(st_data.get('name_idn'))
    if data.ask_deadline:
        await message.answer(
            text=_("Enter new deadline") + " " + _("or skip") + " (YYYY-MM-DD) ⏳:",
            reply_markup=await skip_kb(l=u.language)
        )
        await state.set_state(EdTaskSt.deadline)

    else:
        await message.answer(
            text=_("Enter new note") + " " + _("or skip") + " 📃:",
            reply_markup=await skip_kb(l=u.language)
        )
        await state.set_state(EdTaskSt.note)


@router.message(EdTaskSt.deadline)
async def edit_task_deadline(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user, ex='head,')
    deadline = message.text
    await state.update_data(deadline=await skipper(data=deadline))

    await message.answer(
        text=_("Enter new note") + " " + _("or skip") + " 📃:",
        reply_markup=await skip_kb(l=u.language)
    )
    await state.set_state(EdTaskSt.note)


@router.message(EdTaskSt.note)
async def edit_task_note(
        mess: types.Message,
        state: FSMContext
):
    u = await vld(o=mess, u=mess.from_user)
    note = await skipper(data=mess.text.strip())
    st_data = await state.get_data()
    idn = st_data.get("idn")
    cli_name = st_data.get("cli_name")
    cli_phone_number = st_data.get("cli_phone_number")
    cli_longitude = st_data.get("cli_longitude")
    cli_latitude = st_data.get("cli_latitude")
    deadline = st_data.get("deadline")

    if cli_name:
        await Task0.column_updater(
            idn=idn,
            col_name="cli_name",
            data=cli_name
        )
        await Task0.column_updater(
            idn=idn,
            col_name="cli_phone_number",
            data=cli_phone_number
        )

    if cli_longitude:
        await Task0.column_updater(
            idn=idn,
            col_name="cli_longitude",
            data=cli_longitude
        )
        await Task0.column_updater(
            idn=idn,
            col_name="cli_latitude",
            data=cli_latitude
        )

    if deadline:
        await Task0.column_updater(
            idn=idn,
            col_name="deadline",
            data=datetime.strptime(deadline, '%Y-%m-%d') + timedelta(
                hours=23, minutes=59,seconds=59) if deadline else None,
        )

    if note:
        await Task0.column_updater(
            idn=idn,
            col_name="description",
            data=note
        )

    await mess.answer(
        text=_("Task updated successfully")+" ✅",
        reply_markup=ReplyKeyboardRemove()
    )

    await state.clear()
    await start_command(
        message=mess,
        state=state,
        user=mess.from_user
    )
