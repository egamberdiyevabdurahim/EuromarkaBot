from asyncio import sleep
from aiogram import Bot
from database_config.config import TOKEN
from loader import Task0, User, Account, _
from utils.logger import error_logger

bot = Bot(token=TOKEN)

async def send_message_with_retry(chat_id, text, parse_mode='HTML', count=1, max_retries=16):
    """Helper function to send messages with retry logic and exponential backoff."""
    try:
        await bot.send_message(
            text=text,
            chat_id=chat_id,
            parse_mode=parse_mode
        )
    except Exception as e:
        if count < max_retries:
            await sleep(2**count)
            await send_message_with_retry(
                chat_id=chat_id,
                text=text,
                parse_mode=parse_mode,
                count=count + 1
            )
        else:
            await error_logger(description=f"⚠️ Failed to send message to {chat_id}: {str(e)}", error_pl="send_message_retry")


async def failed_notifier():
    tasks = await Task0.get_all(ex='AND status = 2')
    for task in tasks:
        if task.send_sms == 1:
            try:
                await Task0.column_updater(
                    idn=task.idn,
                    col_name='sms_sent',
                    data=1
                )
                await Task0.column_updater(
                    idn=task.idn,
                    col_name='send_sms',
                    data=0
                )
                cr_by = await User.get_by_idn(idn=task.created_by)
                emp = await Account.get_data(idn=task.employee)
                text = (f"{task.idn}) -- "+_("Out of deadline")+" ❌\n"
                        f"{emp.name} - "+_("Couldn't complete the task on time")+"!!!")
                await send_message_with_retry(chat_id=cr_by.chat_id, text=text)

            except Exception as e:
                await error_logger(description=f"⚠️ Failed to notify user about task {task.idn}: {str(e)}", error_pl="failed_notifier")
