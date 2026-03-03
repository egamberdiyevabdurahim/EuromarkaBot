import re
from datetime import datetime, timedelta

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove

from buttons.base import (
    skip_kb, choosing_answerable_kb, task0_type_kb, kontra_kb,
    back_skip_bt, confirm_bt, confirmer_bt
)
from filters.role import RoleFilter
from loader import Task0, bot, Account, User, Task0Type, Kontra, _
from main import start_command
from states.base import CrTask0St
from utils.message_deleter import message_deleter
from utils.skipper import skipper
from utils.validator import vld

router = Router()


@router.callback_query(F.data=='task_0', RoleFilter([0,1,2]))
async def create_task_0(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)

    try:
        await call.message.edit_text(
            text=_("Choose one")+" 👇",
            reply_markup=await task0_type_kb(l=u.language)
        )

    except Exception:
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await call.message.answer(
            text=_("Choose one")+" 👇",
            reply_markup=await task0_type_kb(l=u.language)
        )
    await state.set_state(CrTask0St.name)


@router.callback_query(CrTask0St.name)
async def create_task_0_title(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, delete=True)
    title = call.data
    if title != "create":
        data = await Task0Type.get_data(idn=title.split('_')[-1])
        await state.update_data(name=data.name)
        await state.update_data(name_idn=title.split('_')[-1])
        if u.role == 3 and data.ask_client:
            await call.message.answer(
                text=_("Enter client name to search")+" 🔎:",
                reply_markup=await skip_kb(l=u.language) if not data.req_client else ReplyKeyboardRemove()
            )
            await state.set_state(CrTask0St.cli_name_search)

        elif data.ask_deadline:
            await call.message.answer(
                text=_("Enter deadline") + " (YYYY-MM-DD) ⏳:",
                reply_markup=await skip_kb(l=u.language) if not data.req_deadline else ReplyKeyboardRemove()
            )
            await state.set_state(CrTask0St.deadline)

        else:
            await call.message.answer(
                text=_("Enter note") + " 📃:",
                reply_markup=ReplyKeyboardRemove()
            )
            await state.set_state(CrTask0St.note)

    else:
        await call.message.answer(
            text=_("Enter name for new type")+" ✏️:"
        )
        await state.set_state(CrTask0St.name_idn)


@router.message(CrTask0St.name_idn)
async def create_task_0_name_id(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    name_id = message.text
    await state.update_data(name=name_id)
    await message.answer(
        text=_("Location")+" 📍:",
        reply_markup=await confirm_bt(l=u.language)
    )
    await state.set_state(CrTask0St.ask_location)


@router.callback_query(CrTask0St.ask_location)
async def create_task_0_ask_location(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    dt = call.data
    if dt == 'yes':
        await state.update_data(ask_location=1)
        await state.update_data(req_location=0)

    elif dt == 'yes_req':
        await state.update_data(ask_location=1)
        await state.update_data(req_location=1)

    elif dt == 'no':
        await state.update_data(ask_location=0)
        await state.update_data(req_location=0)
    await call.message.edit_text(
        text=_("Client") + ":",
        reply_markup=await confirm_bt(l=u.language)
    )
    await state.set_state(CrTask0St.ask_client)


@router.callback_query(CrTask0St.ask_client)
async def create_task_0_ask_client(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    dt = call.data
    if dt == 'yes':
        await state.update_data(ask_client=1)
        await state.update_data(req_client=0)

    elif dt == 'yes_req':
        await state.update_data(ask_client=1)
        await state.update_data(req_client=1)

    elif dt == 'no':
        await state.update_data(ask_client=0)
        await state.update_data(req_client=0)
    await call.message.edit_text(
        text=_("Deadline") + ":",
        reply_markup=await confirm_bt(l=u.language)
    )
    await state.set_state(CrTask0St.ask_deadline)


@router.callback_query(CrTask0St.ask_deadline)
async def create_task_0_ask_deadline(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    dt = call.data
    if dt == 'yes':
        await state.update_data(ask_deadline=1)
        await state.update_data(req_deadline=0)

    elif dt == 'yes_req':
        await state.update_data(ask_deadline=1)
        await state.update_data(req_deadline=1)

    elif dt == 'no':
        await state.update_data(ask_deadline=0)
        await state.update_data(req_deadline=0)

    await call.message.edit_text(
        text=_("Finish offer") + ":",
        reply_markup=await confirm_bt(l=u.language)
    )
    await state.set_state(CrTask0St.ask_offer)


@router.callback_query(CrTask0St.ask_offer)
async def create_task_0_ask_offer(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    dt = call.data
    if dt == 'yes':
        await state.update_data(ask_offer=1)
        await state.update_data(req_offer=0)

    elif dt == 'yes_req':
        await state.update_data(ask_offer=1)
        await state.update_data(req_offer=1)

    elif dt == 'no':
        await state.update_data(ask_offer=0)
        await state.update_data(req_offer=0)

    await call.message.edit_text(
        text=_("Finish problem") + ":",
        reply_markup=await confirm_bt(l=u.language)
    )
    await state.set_state(CrTask0St.ask_problem)


@router.callback_query(CrTask0St.ask_problem)
async def create_task_0_ask_problem(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, delete=True)
    dt = call.data
    if dt == 'yes':
        await state.update_data(ask_problem=1)
        await state.update_data(req_problem=0)

    elif dt == 'yes_req':
        await state.update_data(ask_problem=1)
        await state.update_data(req_problem=1)

    elif dt == 'no':
        await state.update_data(ask_problem=0)
        await state.update_data(req_problem=0)

    st_data = await state.get_data()
    name = st_data.get('name')
    ask_location = st_data.get('ask_location')
    ask_client = st_data.get('ask_client')
    ask_deadline = st_data.get('ask_deadline')
    ask_offer = st_data.get('ask_offer')
    ask_problem = st_data.get('ask_problem')
    req_location = st_data.get('req_location')
    req_client = st_data.get('req_client')
    req_deadline = st_data.get('req_deadline')
    req_offer = st_data.get('req_offer')
    req_problem = st_data.get('req_problem')


    data = await Task0Type.create(
        name=name,
        created_by=u.idn,
        r_u=True,
        ask_location=ask_location,
        ask_client=ask_client,
        ask_deadline=ask_deadline,
        ask_offer=ask_offer,
        ask_problem=ask_problem,
        req_location=req_location,
        req_client=req_client,
        req_deadline=req_deadline,
        req_offer=req_offer,
        req_problem=req_problem,
    )
    await state.update_data(name_idn=data.idn)
    await call.message.answer(
        text=_("New type created successfully") + " ✅",
        reply_markup=await skip_kb(l=u.language) if not data.req_client else ReplyKeyboardRemove()
    )
    if u.role == 3 and data.ask_client:
        await call.message.answer(
            text=_("Enter client name to search") + " 🔎:",
            reply_markup=await skip_kb(l=u.language) if not data.req_client else ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.cli_name_search)

    elif u.role == 3 and data.ask_location:
        await call.message.answer(
            text=_("Send client location") + " 📍:",
            reply_markup=await skip_kb(l=u.language) if not data.req_location else ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.cli_longitude)

    elif data.ask_deadline:
        await call.message.answer(
            text=_("Enter deadline") + " (YYYY-MM-DD) ⏳:",
            reply_markup=await skip_kb(l=u.language) if not data.req_deadline else ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.deadline)

    else:
        await call.message.answer(
            text=_("Enter note") + " 📃:",
            reply_markup=ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.note)


# @router.callback_query(CrTask0St.ask_deadline)
# async def create_task_0_ask_deadline(mess: types.CallbackQuery, state: FSMContext):
#     u = await vld(o=mess, u=mess.from_user, delete=True)
#     dt = mess.data
#     if dt == 'yes':
#         await state.update_data(ask_deadline=1)
#         await state.update_data(req_deadline=0)
#
#     elif dt == 'yes_req':
#         await state.update_data(ask_deadline=1)
#         await state.update_data(req_deadline=1)
#
#     elif dt == 'no':
#         await state.update_data(ask_deadline=0)
#         await state.update_data(req_deadline=0)
#
#     st_data = await state.get_data()
#     name = st_data.get('name')
#     ask_location = st_data.get('ask_location')
#     ask_client = st_data.get('ask_client')
#     ask_deadline = st_data.get('ask_deadline')
#     req_location = st_data.get('req_location')
#     req_client = st_data.get('req_client')
#     req_deadline = st_data.get('req_deadline')
#
#
#     data = await Task0Type.create(
#         name=name,
#         created_by=u.idn,
#         r_u=True,
#         ask_location=ask_location,
#         ask_client=ask_client,
#         ask_deadline=ask_deadline,
#         req_location=req_location,
#         req_client=req_client,
#         req_deadline=req_deadline,
#     )
#     await state.update_data(name_idn=data.idn)
#     await mess.message.answer(
#         text=_("New type created successfully") + " ✅",
#         reply_markup=await skip_kb(l=u.language) if not data.req_client else None
#     )
#     if u.role == 3 and data.ask_client:
#         await mess.message.answer(
#             text=_("Enter client name to search") + ":",
#             reply_markup=await skip_kb(l=u.language) if not data.req_client else None
#         )
#         await state.set_state(CrTask0St.cli_name_search)
#
#     elif u.role == 3 and data.ask_location:
#         await mess.message.answer(
#             text=_("Send client location") + ":",
#             reply_markup=await skip_kb(l=u.language) if not data.req_location else None
#         )
#         await state.set_state(CrTask0St.cli_longitude)
#
#     elif data.ask_deadline:
#         await mess.message.answer(
#             text=_("Enter deadline") + " (YYYY-MM-DD):",
#             reply_markup=await skip_kb(l=u.language) if not data.req_deadline else None
#         )
#         await state.set_state(CrTask0St.deadline)
#
#     else:
#         await mess.message.answer(
#             text=_("Enter note") + ":",
#             reply_markup=ReplyKeyboardRemove()
#         )
#         await state.set_state(CrTask0St.note)


@router.message(CrTask0St.cli_name_search)
async def create_task_0_cli_name_search(
        message: types.Message,
        state: FSMContext,
        page_size: int = 10,
        page: int = 1,
        cli_name = None,
        user=None
):
    user = user or message.from_user
    u = await vld(o=message, u=user)
    if cli_name is None:
        cli_name = message.text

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
        from_no='cr+t0'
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

    await state.set_state(CrTask0St.cli_name_search_res)


@router.message(CrTask0St.cli_name_search_res)
async def create_task_0_research(
        mess: types.Message,
        state: FSMContext
):
    await vld(o=mess, u=mess.from_user, delete_ex=True)
    await create_task_0_cli_name_search(
        message=mess,
        user=mess.from_user,
        state=state,
        cli_name=mess.text.strip()
    )


@router.callback_query(CrTask0St.cli_name_search_res)
async def create_task_0_cli_name_search_res(call: types.CallbackQuery, state: FSMContext, dt=None):
    u = await vld(o=call, u=call.from_user)
    st_data = await state.get_data()
    d = f"gap-cr+t0_{st_data.get('page_back')}_{st_data.get('cli_name_back')}"
    
    if dt is None:
        dt = call.data

    if '_' in str(dt):
        typed = dt.split("_")[0]
        page = int(dt.split("_")[1])
        data = dt.split("_")[2]

        if typed == "gap":
            await create_task_0_cli_name_search(
                message=call.message,
                user=call.from_user,
                state=state,
                page=page,
                cli_name=data
            )

    else:
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await state.update_data(cli_name=dt)
        client_data = await Kontra.get_data(idn=dt)

        data = await Task0Type.get_data(st_data.get('name_idn'))
        await state.update_data(cli_phone_number=client_data.tel)
        if data.ask_location:
            try:
                await call.message.edit_text(
                    text=_("Send client location")+" 📍:",
                    reply_markup=await back_skip_bt(l=u.language, d=d)
                )
            except Exception:
                await call.message.answer(
                    text=_("Send client location") + " 📍:",
                    reply_markup=await back_skip_bt(l=u.language, d=d)
                )
            await state.set_state(CrTask0St.cli_longitude)

        elif data.ask_deadline:
            await call.message.answer(
                text=_("Enter deadline") + " (YYYY-MM-DD) ⏳:",
                reply_markup=await skip_kb(l=u.language) if not data.req_deadline else ReplyKeyboardRemove()
            )
            await state.set_state(CrTask0St.deadline)

        else:
            await call.message.answer(
                text=_("Enter note") + " 📃:",
                reply_markup=ReplyKeyboardRemove()
            )
            await state.set_state(CrTask0St.note)


@router.callback_query(CrTask0St.cli_longitude)
async def create_task_0_cli_longitude_skip(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, delete=True)
    st_data = await state.get_data()
    await state.update_data(cli_longitude=None, cli_latitude=None)
    data = await Task0Type.get_data(st_data.get('name_idn'))
    if data.ask_deadline:
        await call.message.answer(
            text=_("Enter deadline") + " (YYYY-MM-DD) ⏳:",
            reply_markup=await skip_kb(l=u.language) if not data.req_deadline else ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.deadline)

    else:
        await call.message.answer(
            text=_("Enter note") + " 📃:",
            reply_markup=ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.note)


@router.message(CrTask0St.cli_longitude)
async def create_task_0_cli_location(message: types.Message, state: FSMContext):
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
            text=_("Enter deadline")+" (YYYY-MM-DD) ⏳:",
            reply_markup=await skip_kb(l=u.language) if not data.req_deadline else ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.deadline)

    else:
        await message.answer(
            text=_("Enter note") + " 📃:",
            reply_markup=ReplyKeyboardRemove()
        )
        await state.set_state(CrTask0St.note)


@router.message(CrTask0St.deadline)
async def create_task_0_deadline(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user, ex='head,')
    deadline = message.text
    await state.update_data(deadline=await skipper(data=deadline))

    mess = await message.answer(text='.', reply_markup=ReplyKeyboardRemove())
    await mess.delete()

    await message.answer(
        text=_("Enter note")+" 📃:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(CrTask0St.note)


@router.message(CrTask0St.note)
async def create_task_0_note(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user, ex='head,')
    note = message.text
    await state.update_data(note=note)
    if u.role != 3:
        await message.answer(
            text=_("Choose answerable")+":",
            reply_markup=await choosing_answerable_kb(u=u)
        )
        await state.set_state(CrTask0St.employee)


@router.callback_query(CrTask0St.employee)
async def create_task_0_answerable_tick(
        call: types.CallbackQuery | types.Message,
        state: FSMContext,
        employee=None
):
    u = await vld(o=call, u=call.from_user, ex='head,')
    if not employee:
        employee = call.data

    idn, data = employee.split("_")
    if idn == "send":
        await create_task_0_answerable_confirm(
            call=call,
            state=state,
            employees=data.split("+")
        )

    elif idn == "all":
        dats = []
        if u.head is None:
            dats += await User.get_all(ex="AND role = 1")

            dats += await User.get_all(ex="AND role = 2")

            dats += await User.get_all(ex="AND role = 3")

        elif u.role == 1:
            dats += await User.get_all(ex="AND role = 2")

            dats += await User.get_all(ex="AND role = 3")

        elif u.role == 2:
            dats += await User.get_by_head(u.account)

        alls = []
        conflict = set()
        for i in dats:
            if i.account not in conflict:
                conflict.add(i.account)
                alls.append(i.idn)

        await create_task_0_answerable_confirm(
            call=call,
            state=state,
            employees=alls
        )

    else:
        # "1_1-1+2+3+45"
        tick, ticks = data.split("-")
        dat = ticks.split("+")
        if tick == '0':
            dat.remove(str(idn))

        if tick == '1':
            dat.append(str(idn))

        try:
            dat.remove('')

        except Exception:
            pass

        await call.message.edit_text(
            text=_("Choose answerable") + ":",
            reply_markup=await choosing_answerable_kb(u=u, ticks=dat)
        )
        await state.set_state(CrTask0St.employee)


async def create_task_0_answerable_confirm(call: types.CallbackQuery, state: FSMContext, employees=None):
    u = await vld(o=call, u=call.from_user, ex="head,")
    await state.update_data(employees=employees)

    answerable_names = ""
    for i in employees:
        user = await Account.get_data(idn=int(i))
        if len(answerable_names) == 0:
            answerable_names += f"{user.name}"

        else:
            answerable_names += f", {user.name}"

    await call.message.edit_text(
        text=_("Are your sure to send this task to these workers")+f": {answerable_names} ❓",
        reply_markup=await confirmer_bt(l=u.language)
    )
    await state.set_state(CrTask0St.confirm)


async def get_cli_name_by_data(cli_name):
    rea_by = await Kontra.get_data(idn=cli_name)
    return f"{rea_by.name}"


@router.callback_query(CrTask0St.confirm)
async def create_task_0_answerable(
        call: types.CallbackQuery | types.Message,
        state: FSMContext
):
    u = await vld(o=call, u=call.from_user)
    data = await state.get_data()
    employees = data.get("employees")

    if call.data == "no":
        await call.message.edit_text(
            text=_("Choose answerable") + ":",
            reply_markup=await choosing_answerable_kb(u=u, ticks=employees)
        )
        await state.set_state(CrTask0St.employee)

    elif call.data == "yes":
        await message_deleter(
            u_id=call.from_user.id,
            message_id=call.message_id if isinstance(call, types.Message) else call.message.message_id
        )
        cli_name = ''
        if u.role == 3:
            cli_name = await get_cli_name_by_data(cli_name=data.get('cli_name'))

        answerable_names = ""
        for i in employees:
            user = await Account.get_data(idn=int(i))
            if len(answerable_names) == 0:
                answerable_names += f"{user.name}"

            else:
                answerable_names += f", {user.name}"

            allowed_heads = []
            current_user = user
            seen_users = set()
            while current_user and current_user.head and current_user.head not in seen_users:
                seen_users.add(current_user.head)
                allowed_heads.append(str(current_user.head))
                current_user = await Account.get_data(idn=current_user.head)

            allowed = ",".join(allowed_heads)

            await Task0.create(
                name=data.get('name'),
                name_idn=data.get('name_idn'),
                description=data.get('note'),
                cli_name=data.get('cli_name'),
                cli_phone_number=data.get('cli_phone_number'),
                cli_longitude=data.get('cli_longitude'),
                cli_latitude=data.get('cli_latitude'),
                deadline=datetime.strptime(
                    data.get('deadline'), '%Y-%m-%d') + timedelta(
                    hours=23, minutes=59,seconds=59) if data.get('deadline') else None,
                employee=user.idn,
                created_by=u.account,
                is_available_for=allowed
            )

            users = await User.get_by_account(account=int(i))
            for user in users:
                await bot.send_message(
                    chat_id=user.chat_id,
                    text=_("You have a new task", locale=user.language)+":\n\n"+
                         f"🔹 <b>" + _("Title", locale=user.language)+f"</b>: {data.get('name')}\n"
                         f"📄 <b>" + _("Description", locale=user.language) + f"</b>: {data.get('note')}\n"+
                         f"👤 <b>" + _("Client", locale=user.language) + f"</b>: {cli_name} ({data.get('cli_phone_number', '')})\n"+
                         f"📍 <b>" + _("Location", locale=user.language) + f"</b>: {'✅' if data.get('cli_longitude') else '❌'}\n"+
                         f"⏳ <b>" + _("Deadline", locale=user.language) + f"</b>: {data.get('deadline') or _('No deadline')}",
                    parse_mode='HTML',
                    reply_markup=ReplyKeyboardRemove()
                )

        await bot.send_message(
            text=_("Task created")+":\n"
                 f"🔹 <b>"+_("Title")+f"</b>: {data.get('name')}\n"
                 f"📄 <b>"+_("Description")+f"</b>: {data.get('note')}\n"
                 f"👤 <b>"+_("Client")+f"</b>: {cli_name} ({data.get('cli_phone_number')})\n" 
                 f"📍 <b>"+_("Location")+f"</b>: {'✅' if data.get('cli_longitude') else '❌'}\n"
                 f"⏳ <b>"+_("Deadline")+f"</b>: {data.get('deadline') or _('No deadline')}\n"
                 f"👤 <b>"+_("Answerable")+f"</b>: {answerable_names}",
            parse_mode='HTML',
            chat_id=call.from_user.id,
            reply_markup=ReplyKeyboardRemove()
        )

        await state.clear()
        mess = call if isinstance(call, types.Message) else call.message
        await start_command(
            message=mess,
            state=state,
            user=call.from_user
        )