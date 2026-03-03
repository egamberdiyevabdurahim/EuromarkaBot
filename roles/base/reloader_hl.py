from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
import asyncio

from buttons.base import main_menu_kb
from filters.role import RoleFilter
from loader import bot, Account, _, User
from database_config.config import GROUP_ID, DEVELOPER_ID
from utils.validator import vld

router = Router()


@router.callback_query(F.data == 'reload', RoleFilter([0, 1, 2]))
async def reload_hd(call: types.CallbackQuery, state: FSMContext):
    await vld(o=call, u=call.from_user)
    u = await User.get_data(chat_id=call.from_user.id, ex="role, account,")
    acc = await Account.get_data(idn=u.account)

    await call.message.edit_text(
        text=f"{acc.name}\n" + _("Hello, choose") + "👇",
        reply_markup=await main_menu_kb(u=u, st_r=1),
        parse_mode='HTML'
    )

    asyncio.create_task(sync_topics())
    await asyncio.sleep(1.5)

    await call.message.edit_text(
        text=f"{acc.name}\n" + _("Hello, choose") + "👇",
        reply_markup=await main_menu_kb(u=u, st_r=2),
        parse_mode='HTML'
    )


async def sync_topics():
    """Background topic sync task"""
    topics = await Account.get_all()
    results = []

    for topic in topics:
        if topic.is_name_edited == 1 and topic.thread_id:
            try:
                await bot.edit_forum_topic(
                    chat_id=GROUP_ID,
                    message_thread_id=topic.thread_id,
                    name=topic.name
                )
                await Account.column_updater(
                    idn=topic.idn,
                    col_name="is_name_edited",
                    data=0
                )
                results.append(f"✅ Renamed topic {topic.thread_id} to “{topic.name}”")
                await asyncio.sleep(0.4)  # small throttle to avoid rate limit
            except Exception as e:
                results.append(f"⚠️ Topic {topic.thread_id}: {e}")

    summary = "\n".join(results) if results else "No topics to sync"
    await bot.send_message(chat_id=DEVELOPER_ID, text=summary)
