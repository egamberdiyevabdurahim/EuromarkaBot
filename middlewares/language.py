from aiogram.utils.i18n import I18nMiddleware

from loader import User


async def get_lang(user_id):
    user = await User.get_data(chat_id=user_id)
    if user:
        return user.language
    return "en"


class LanguageMiddleware(I18nMiddleware):
    async def get_locale(self, event, data) -> str:
        user = getattr(event, "from_user", data.get("event_from_user"))
        return await get_lang(user.id) if user else "en"
