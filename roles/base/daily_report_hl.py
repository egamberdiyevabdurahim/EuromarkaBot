import re

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove, InputMediaPhoto, InputMediaVideo, InputMediaAudio

from buttons.base import kontra_kb, vilayet_kb, back_bt, back_skip_bt, skip_bt, done_kb
from database_config.config import GROUP_ID
from filters.role import RoleFilter
from loader import Account, Kontra, DailyReport, _, bot
from main import start_command
from states.base import CreateDailyReportSt
from utils.message_deleter import message_deleter
from utils.skipper import skipper
from utils.validator import vld

router = Router()


@router.callback_query(F.data=='create_daily_report', RoleFilter([0,1,2,3,4]))
async def create_daily_report(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)

    await call.message.edit_text(
        text=_("Send location") + " 📍:",
        reply_markup=await back_skip_bt(l=u.language)
    )
    await state.set_state(CreateDailyReportSt.longitude)


@router.callback_query(CreateDailyReportSt.longitude)
async def create_daily_report_long_cl(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)

    if call.data == "skip":
        pass

    await call.message.answer(
        text=_("Enter note") + " 📃:"
    )
    await state.set_state(CreateDailyReportSt.note)


@router.message(CreateDailyReportSt.longitude)
async def create_daily_report_long(mess: types.Message, state: FSMContext):
    await vld(o=mess, u=mess.from_user)

    if mess.location:
        await state.update_data(longitude=mess.location.longitude)
        await state.update_data(latitude=mess.location.latitude)

    await mess.answer(
        text=_("Enter note") + "📃:"
    )
    await state.set_state(CreateDailyReportSt.note)
    # await mess.mess.answer(
    #     text=_("Enter client name to search") + ":",
    #     reply_markup=None if u.role == 3 else await skip_kb(l=u.language)
    # )
    # await state.set_state(CreateDailyReportSt.cli_name_to_search)


@router.message(CreateDailyReportSt.cli_name_to_search)
async def create_daily_report_cli_name_search(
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

    if u.role != 3:
        ms = await message.answer(text='.', reply_markup=ReplyKeyboardRemove())
        await ms.delete()

    if not await skipper(cli_name):
        await message_deleter(
            u_id=user.id,
            message_id=message.message_id
        )
        await message.answer(
            text=_("Enter note")+" 📃:"
        )
        await state.set_state(CreateDailyReportSt.note)

    else:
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
            from_no='cr+dr'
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

        await state.set_state(CreateDailyReportSt.cli_name)


@router.message(CreateDailyReportSt.cli_name)
async def create_daily_report_0_research(
        mess: types.Message,
        state: FSMContext
):
    await vld(o=mess, u=mess.from_user, delete_ex=True)
    await create_daily_report_cli_name_search(
        message=mess,
        user=mess.from_user,
        state=state,
        cli_name=mess.text.strip()
    )


@router.callback_query(CreateDailyReportSt.cli_name)
async def create_daily_report_cli_name_search_res(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)
    st_data = await state.get_data()
    d = f"gap-cr+dr_{st_data.get('page_back')}_{st_data.get('cli_name_back')}"

    if '_' in str(call.data):
        typed = call.data.split("_")[0]
        page = int(call.data.split("_")[1])
        data = call.data.split("_")[2]

        if typed == "gap":
            await create_daily_report_cli_name_search(
                message=call.message,
                user=call.from_user,
                state=state,
                page=page,
                cli_name=data
            )

    elif call.data == "create":
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await call.message.answer(
            text=_("Enter new client name")+"("+_("Name")+" "+_("Surname")+" ✏️:",
            reply_markup=await back_bt(l=u.language, d=d)
        )
        await state.set_state(CreateDailyReportSt.name_cli)

    else:
        await message_deleter(u_id=call.from_user.id, message_id=call.message.message_id)
        await state.update_data(cli=call.data)
        client_data = await Kontra.get_data(idn=call.data)
        if client_data.tel is None:
            await call.message.answer(
                text=_("Enter client phone number")+"(+998123456789) 📞:",
                reply_markup=await back_bt(l=u.language, d=d)
            )
            await state.set_state(CreateDailyReportSt.cli_phone_number)

        else:
            await call.message.answer(
                text=_("Enter note")+" 📃:",
                reply_markup=await back_bt(l=u.language, d=d)
            )
            await state.set_state(CreateDailyReportSt.note)


@router.message(CreateDailyReportSt.name_cli)
async def create_daily_report_0_name_cli(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user, delete=True)
    name_cli = message.text
    await state.update_data(name_cli=name_cli)
    await message.answer(
        text=_("Enter new client phone number")+"(+998123456789) 📞:"
    )
    await state.set_state(CreateDailyReportSt.tel)


@router.message(CreateDailyReportSt.tel)
async def create_daily_report_0_tel(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)
    tel = message.text
    await state.update_data(tel=tel)
    await message.answer(
        text=_("Choose region")+" 🌍:",
        reply_markup=await vilayet_kb()
    )
    await state.set_state(CreateDailyReportSt.vilayet)


@router.callback_query(CreateDailyReportSt.vilayet)
async def create_daily_report_0_unvan(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)
    vilayet, vilayet_name = call.data.split('_')
    await state.update_data(vilayet=vilayet, vilayet_name=vilayet_name)
    await call.message.answer(
        text=_("Enter address")+" 📍:"
    )
    await state.set_state(CreateDailyReportSt.unvan)


@router.message(CreateDailyReportSt.unvan)
async def create_daily_report_0_unvan(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    unvan = message.text
    st_data = await state.get_data()
    name_cli = st_data.get('name_cli')
    tel = st_data.get('tel')
    vilayet = st_data.get('vilayet')
    vilayet_name = st_data.get('vilayet_name')

    acc = await Account.get_data(idn=u.account)

    data = await Kontra.create(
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

    await state.update_data(cli_name=data.idn)
    await message.answer(
        text=_("Enter note")+" 📃:"
    )
    await state.set_state(CreateDailyReportSt.note)


@router.message(CreateDailyReportSt.cli_phone_number)
async def create_daily_report_0_cli_phone_number(message: types.Message, state: FSMContext):
    await vld(o=message, u=message.from_user)
    cli_phone_number = message.text
    await state.update_data(cli_phone_number=cli_phone_number)
    await message.answer(
        text=_("Enter note")+" 📃:"
    )
    await state.set_state(CreateDailyReportSt.note)


async def get_cli_name_by_data(cli_name):
    rea_by = await Kontra.get_data(idn=cli_name)
    return f"{rea_by.name}"


@router.message(CreateDailyReportSt.note)
async def create_daily_report_0_note(message: types.Message, state: FSMContext):
    u = await vld(o=message, u=message.from_user)
    await message.answer(
        text=_("Send Photos/Videos/Voices")+":",
        reply_markup=await skip_bt(l=u.language)
    )
    await state.update_data(note=message.text.strip(), l=u.language)
    await state.set_state(CreateDailyReportSt.images)


@router.message(CreateDailyReportSt.images)
async def create_daily_report_0_photo(message: types.Message, state: FSMContext):
    access = True
    if message.photo:
        media_items = message.photo
        highest_quality_photo = media_items[-1]
        file_id = highest_quality_photo.file_id

        data = await state.get_data()
        if 'images' in data:
            data['images'].append(file_id)
        else:
            data['images'] = [file_id]

        await state.update_data(images=data['images'])

    elif message.video:
        media_item = message.video
        file_id = media_item.file_id

        data = await state.get_data()
        if 'videos' in data:
            data['videos'].append(file_id)
        else:
            data['videos'] = [file_id]

        await state.update_data(videos=data['videos'])

    elif message.voice:
        media_item = message.voice
        file_id = media_item.file_id

        data = await state.get_data()
        if 'voices' in data:
            data['voices'].append(file_id)
        else:
            data['voices'] = [file_id]

        await state.update_data(voices=data['voices'])

    elif message.video_note:
        media_item = message.video_note
        file_id = media_item.file_id

        data = await state.get_data()
        if 'video_notes' in data:
            data['video_notes'].append(file_id)
        else:
            data['video_notes'] = [file_id]

        await state.update_data(video_notes=data['video_notes'])

    else:
        data = await state.get_data()
        access = False
        await message.answer(
            text=_("Please send correct argument", locale=data.get('l'))+" ❗️"
        )

    if access:
        data = await state.get_data()
        await message.answer(
            text=_("Added, to end tap done", locale=data.get('l')),
            reply_markup=await done_kb(l=data.get('l'))
        )

    else:
        await message.answer(
            text=_("Something went wrong", locale=data.get('l'))+" ⚠️"
        )



@router.callback_query(CreateDailyReportSt.images)
async def create_daily_report_0_photo_cl(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user)

    if call.data == "done" or call.data == "skip":
        data = await state.get_data()
        await state.clear()
        await create_daily_report_0_end(
            message=call.message,
            data=data,
            state=state,
            u=u
        )


async def create_daily_report_0_end(message: types.Message, data, state: FSMContext, u):
    await message.answer(
        text=_("DailyReport created successfully") + " ✅",
        parse_mode='HTML'
    )

    await start_command(
        message=message,
        state=state,
        user=message.from_user
    )

    note = data.get('note')
    longitude = data.get("longitude", '')
    latitude = data.get("latitude", '')
    images = data.get('images')
    videos = data.get('videos')
    voices = data.get('voices')
    video_notes = data.get('video_notes')

    photo = ''
    if images:
        for i in images:
            if len(photo) > 0:
                photo += f"|{i}"

            else:
                photo = f"{i}"

    video = ''
    if videos:
        for i in videos:
            if len(video) > 0:
                video += f"|{i}"

            else:
                video = f"{i}"

    voice = ''
    if voices:
        for i in voices:
            if len(voice) > 0:
                voice += f"|{i}"

            else:
                voice = f"{i}"

    video_note = ''
    if video_notes:
        for i in video_notes:
            if len(video_note) > 0:
                video_note += f"|{i}"

            else:
                video_note = f"{i}"

    ins_user = await Account.get_data(idn=u.account)
    if not ins_user.thread_id:
        dat = await bot.create_forum_topic(
            chat_id=GROUP_ID,
            name=ins_user.name
        )
        await Account.column_updater(
            idn=u.account,
            col_name="thread_id",
            data=dat.message_thread_id
        )
        ins_user = await Account.get_data(idn=u.account)

    images2 = []
    if images:
        for i in images:
            images2.append(InputMediaPhoto(media=i))

    videos2 = []
    if videos:
        for i in videos:
            videos2.append(InputMediaVideo(media=i))

    voices2 = []
    if voices:
        for i in voices:
            voices2.append(InputMediaAudio(media=i))

    try:
        th_id = ins_user.thread_id
        if len(str(longitude)) > 1:
            await bot.send_location(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                longitude=longitude,
                latitude=latitude,
            )
            await bot.send_location(
                chat_id=GROUP_ID,
                message_thread_id=2,
                longitude=longitude,
                latitude=latitude,
            )

        if images:
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                media=images2
            )
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=2,
                media=images2
            )

        if videos:
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                media=videos2
            )
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=2,
                media=videos2
            )

        if voices:
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                media=voices2
            )
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=2,
                media=voices2
            )

        if video_notes:
            for i in video_notes:
                await bot.send_video_note(
                    chat_id=GROUP_ID,
                    message_thread_id=th_id,
                    video_note=i
                )
                await bot.send_video_note(
                    chat_id=GROUP_ID,
                    message_thread_id=2,
                    video_note=i
                )

        await bot.send_message(
            chat_id=GROUP_ID,
            message_thread_id=th_id,
            text=f"{note}"
        )
        await bot.send_message(
            chat_id=GROUP_ID,
            message_thread_id=2,
            text=f"{ins_user.name}:\n\n{note}"
        )

    except Exception:
        dat = await bot.create_forum_topic(
            chat_id=GROUP_ID,
            name=ins_user.name
        )
        await Account.column_updater(
            idn=u.account,
            col_name="thread_id",
            data=dat.message_thread_id
        )
        ins_user = await Account.get_data(idn=u.account)

        th_id = ins_user.thread_id
        if len(str(longitude)) > 1:
            await bot.send_location(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                longitude=longitude,
                latitude=latitude,
            )
            await bot.send_location(
                chat_id=GROUP_ID,
                message_thread_id=2,
                longitude=longitude,
                latitude=latitude,
            )

        if images:
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                media=images2
            )
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=2,
                media=images2
            )

        if videos:
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                media=videos2
            )
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=2,
                media=videos2
            )

        if voices:
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=th_id,
                media=voices2
            )
            await bot.send_media_group(
                chat_id=GROUP_ID,
                message_thread_id=2,
                media=voices2
            )

        if video_notes:
            for i in video_notes:
                await bot.send_video_note(
                    chat_id=GROUP_ID,
                    message_thread_id=th_id,
                    video_note=i
                )
                await bot.send_video_note(
                    chat_id=GROUP_ID,
                    message_thread_id=2,
                    video_note=i
                )

        await bot.send_message(
            chat_id=GROUP_ID,
            message_thread_id=th_id,
            text=f"{note}"
        )
        await bot.send_message(
            chat_id=GROUP_ID,
            message_thread_id=2,
            text=f"{ins_user.name}:\n\n{note}"
        )

    await DailyReport.create(
        ins_user=ins_user.name,
        qeyd=note,
        manager=u.account,
        manager_name=ins_user.name,
        kontra=data.get('cli'),
        kontra_name='',
        location=f"{latitude},{longitude}",
        photo=photo,
        video=video,
        voice_m=voice,
        video_m=video_note,
    )
