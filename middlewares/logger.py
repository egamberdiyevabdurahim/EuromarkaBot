from traceback import format_exc

from aiogram.types import Update
from aiogram.dispatcher.middlewares.base import BaseMiddleware

from loader import bot
from utils.logger import create_error_entry
from utils.notifier import notice_developer


class ErrorLoggingMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Update, data: dict):
        try:
            # Proceed with the handler
            return await handler(event, data)
        except Exception as e:
            # Extract username ID and traceback
            user_id = getattr(data.get("event_from_user"), "id", None) or event.message.from_user.id
            traceback_info = format_exc()
            data = f"{traceback_info}/{str(e)}/{user_id}"

            await bot.send_message(
                text="Qandaydir xatolik, qaytadan urunib ko'ring yoki /help ga murojat qiling!",
                chat_id=user_id
            )
            await notice_developer(message=data)

            # Log the detailed error
            await create_error_entry(
                description=str(e),
                user_id=user_id,
            )
            raise  # Re-raise the exception for proper handling
