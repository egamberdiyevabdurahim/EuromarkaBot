from aiogram.types import Message, CallbackQuery

from loader import Errors, History


async def error_logger(u_idn = None, description=None, error_pl = None):
    await Errors.create(
        user=u_idn,
        description=description,
        error_pl=error_pl
    )
    return None


async def logger(obj: Message | CallbackQuery, u_idn):
    try:
        await History.create(
            user=u_idn,
            message=obj.text if isinstance(obj, Message) else obj.data,
            message_id=obj.message_id if isinstance(obj, Message) else obj.message.message_id
        )
        return True

    except Exception as e:
        await error_logger(u_idn=u_idn, description=e, error_pl="activity_maker")
        return None
