from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from database_config.config import DEVELOPER_ID
from loader import User
from utils.logger import error_logger


class RoleFilter(BaseFilter):
    def __init__(self, roles: list[int]):
        self.roles = roles

    async def __call__(self, obj: Message | CallbackQuery):
        chat_id = obj.from_user.id
        user = await User.get_data(chat_id=chat_id, ex='role,')
        try:
            if user:
                if user.role not in self.roles:
                    if int(chat_id) == int(DEVELOPER_ID):
                        return True

                    return False

                return True

            else:
                return True

        except Exception as e:
            await error_logger(u_idn=user.idn, description=e, error_pl='RoleFilter')
            return False
