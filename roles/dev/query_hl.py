import re
import io

from aiogram import types, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove, BufferedInputFile

from buttons.base import confirmer_bt
from database_config.db_settings import execute_query
from filters.role import RoleFilter
from loader import bot
from states.base import QuerySt
from utils.validator import vld

router = Router()


def escape_md(text: str) -> str:
    """
    Safely escape Telegram MarkdownV2 special characters.
    Covers all reserved symbols.
    """
    if not text:
        return ""

    escape_chars = [
        '_', '*', '[', ']', '(', ')', '~', '`',
        '>', '#', '+', '-', '=', '|', '{', '}',
        '.', '!'
    ]
    for ch in escape_chars:
        text = text.replace(ch, f'\\{ch}')
    return text


@router.message(Command("for_masterphone"), RoleFilter([208]))
async def query_hd(mess: types.Message, state: FSMContext):
    await vld(o=mess, u=mess.from_user)

    await bot.send_message(
        chat_id=mess.from_user.id,
        text="Write query:"
    )
    await state.set_state(QuerySt.data)


@router.message(QuerySt.data, RoleFilter([]))
async def query_data_hd(mess: types.Message, state: FSMContext):
    await vld(o=mess, u=mess.from_user)

    data = mess.text
    await state.update_data(query=data)
    await mess.answer(
        text=f"Are you sure that you want to execute this query?\n\n"
             f"query: <<{data}>>",
        reply_markup=await confirmer_bt(l='en', typ=1)
    )
    await state.set_state(QuerySt.confirm)

@router.message(QuerySt.confirm, RoleFilter([]))
async def query_confirm_hd(mess: types.Message, state: FSMContext):
    await vld(o=mess, u=mess.from_user)

    g_data = mess.text.strip().lower()
    st_data = await state.get_data()
    query = st_data.get("query")

    if g_data == "yes":
        try:
            data = await execute_query(query=query, fetch='all')

            if data:
                preview_rows = data[:10]
                formatted_preview = "\n".join(str(row) for row in preview_rows)

                # HTML-escape everything that can break Telegram formatting
                from html import escape
                safe_query = escape(query)
                safe_preview = escape(formatted_preview)

                text = (
                    f"✅ <b>Query executed successfully.</b>\n\n"
                    f"<b>Query:</b>\n<code>{safe_query}</code>\n\n"
                    f"<b>Fetched:</b> {len(data)} rows.\n"
                    f"Showing first 10 rows:\n<pre>{safe_preview}</pre>"
                )

                await mess.answer(
                    text=text,
                    parse_mode="HTML",
                    reply_markup=ReplyKeyboardRemove()
                )

                # Send full data as file if large
                full_str = "\n".join(str(row) for row in data)
                if len(full_str) > 3000:
                    file = io.BytesIO(full_str.encode())
                    await mess.answer_document(
                        document=BufferedInputFile(file.read(), filename="query_result.txt"),
                        caption="📄 Full query result"
                    )

            else:
                await mess.answer(
                    text="✅ Query executed successfully, but no data was returned.",
                    reply_markup=ReplyKeyboardRemove()
                )

        except Exception as e:
            from html import escape
            err_text = escape(str(e))
            safe_query = escape(query)
            await mess.answer(
                text=f"❌ <b>Query execution failed.</b>\n\n"
                     f"<b>Query:</b>\n<code>{safe_query}</code>\n\n"
                     f"<b>Error:</b>\n<pre>{err_text}</pre>",
                parse_mode="HTML",
                reply_markup=ReplyKeyboardRemove()
            )

    else:
        from html import escape
        safe_query = escape(query)
        await mess.answer(
            text=f"❌ Operation cancelled.\n\n"
                 f"<b>Query:</b>\n<code>{safe_query}</code>",
            parse_mode="HTML",
            reply_markup=ReplyKeyboardRemove()
        )

    await state.clear()


