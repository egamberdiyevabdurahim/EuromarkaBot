import aiogram.types
from aiogram.types import Message, CallbackQuery

from loader import User
from utils.logger import logger, error_logger
from utils.message_deleter import message_deleter
from utils.message_sender import send_m


async def vld(
        o: Message | CallbackQuery = None,
        u: aiogram.types.User = None,
        ans: bool = True,
        ans_mg: str = None,
        ans_url: str = None,
        show_alert: bool = None,
        delete: bool = False,
        delete_ex: bool = False,
        delete_ex_ex: bool = False,
        val_type: int = None,
        r_u = None, # Not works
        ex: str = ''
):
    user = await User.get_data(chat_id=u.id, ex='role, account,' + ex)
    u_idn = user.idn

    try:
        await logger(obj=o, u_idn=user.idn)

        is_cb = isinstance(o, CallbackQuery)
        msg_id = o.message.message_id if is_cb else o.message_id

        if ans and is_cb:
            await o.answer(text=ans_mg, show_alert=show_alert, url=ans_url)

        for offset, flag in enumerate((delete, delete_ex, delete_ex_ex)):
            if flag:
                await message_deleter(u_id=u.id, message_id=msg_id - offset)

        validators = {
            1: (lambda txt: txt.isalpha(), "Xatolik: Kiritilgan narsa harf bo'lishi kerak"),
            2: (lambda txt: txt.isnumeric(), "Xatolik: Kiritilgan narsa son bo'lishi kerak"),
            3: (lambda txt: txt.replace(' ', '').isalnum(), "Xatolik: Kiritilgan narsa hammasi harf-numerik bo'lishi kerak"),
        }
        if val_type in validators:
            check, error_msg = validators[val_type]
            text = o.text if hasattr(o, 'text') else ''
            if not check(text):
                await send_m(u=u, ms=error_msg)
                return None

        return user

    except Exception as e:
        await error_logger(u_idn=u_idn, description=e, error_pl="validator")
        return None
