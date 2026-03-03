from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware, types, F, Router
from aiogram.enums import ChatMemberStatus
from aiogram.types import InlineKeyboardButton, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from buttons.for_user import main_bt
from loader import Channel, bot
from utils.notifier import notice_developer

router = Router()


class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
            self,
            handler: Callable[[types.Update, Dict[str, Any]], Awaitable[Any]],
            event: types.Update,
            data: Dict[str, Any]
    ) -> Any:
        if event.message and event.message.text and ("/start" or "no") in event.message.text:
            return await handler(event, data)  # Skip if no username ID is found
        user_id = event.message.from_user.id if event.message else None

        if not user_id:
            return await handler(event, data)  # Skip if no username ID is found

        # Check all required channels
        unsubscribed_channels = [
            channel for channel in await Channel.get_all_channels_for_sbs_on_tg() or []
            if not await check_subscription_global(
                user_id=user_id,
                channel=channel.chat_id,
                is_telegram=channel.is_telegram
            )
        ]

        if not unsubscribed_channels:
            # User is subscribed to all required channels
            return await handler(event, data)

        unsubscribed_channels += await Channel.get_all_channels_for_sbs_without_tg()

        # Show subscription prompt
        keyboard = InlineKeyboardBuilder()
        for channel in unsubscribed_channels:
            keyboard.row(InlineKeyboardButton(
                text=channel.name,
                url=channel.url,
            ))
        keyboard.row(InlineKeyboardButton(
            text="Obuna bo'ldim ✅",
            callback_data=f"check_subscription"
        ))
        keyboard = keyboard.as_markup()

        if event.message:
            await event.message.answer(
                "Botimizdan foydalanish uchun shu larga obuna bo'lishingizni so'rab qolamiz😇",
                reply_markup=keyboard
            )
        return None  # Block further processing


@router.callback_query(F.data == "check_subscription")
async def handle_subscription_callback(call: CallbackQuery):
    user_id = call.from_user.id

    # Fetch unsubscribed channels directly
    unsubscribed_channels = [
        channel for channel in await Channel.get_all_channels_for_sbs_on_tg()
        if not await check_subscription_global(
            user_id=user_id,
            channel=channel.chat_id,
            is_telegram=channel.is_telegram
        )
    ]

    if not unsubscribed_channels:
        # User is subscribed to all channels
        await call.message.edit_text(
            "✅ Obuna bo'lganingiz uchun rahmat. Endi botni ishlatishingiz mumkin😇"
        )
        menu = main_bt

        # Send welcome obj
        await call.message.answer(
            text=f"Assalamu Aleykum\n{call.from_user.first_name}, Botimizga Xush Kelibsiz😊!\n\n"
                 f"Xatolar, Maslahatlar Uchun /support",
            reply_markup=await menu(lang='uz')
        )
    else:
        unsubscribed_channels += await Channel.get_all_channels_for_sbs_without_tg()

        # User still needs to subscribe
        keyboard = InlineKeyboardBuilder()
        for channel in unsubscribed_channels:
            keyboard.row(InlineKeyboardButton(
                text=channel.name,
                url=channel.url,
            ))
        keyboard.row(InlineKeyboardButton(
            text="Obuna bo'ldim ✅",
            callback_data=f"check_subscriptions"
        ))
        await call.message.edit_text(
            "❌ Siz hali ham bularga obuna bo'lmadingiz. Botni ishlatish uchun obuna bo'lishingizni so'raymiz 😇\n",
            reply_markup=keyboard.as_markup()
        )
        await call.answer()  # Acknowledge the callback


@router.callback_query(F.data == "check_subscriptions")
async def handle_subscription_callback(call: CallbackQuery):
    user_id = call.from_user.id

    # Fetch unsubscribed channels directly
    unsubscribed_channels = [
        channel for channel in await Channel.get_all_channels_for_sbs_on_tg()
        if not await check_subscription_global(
            user_id=user_id,
            channel=channel.chat_id,
            is_telegram=channel.is_telegram
        )
    ]

    if not unsubscribed_channels:
        # User is subscribed to all channels
        await call.message.edit_text(
            "✅ Obuna bo'lganingiz uchun rahmat. Endi botni ishlatishingiz mumkin😇"
        )
        menu = main_bt

        # Send welcome obj
        await call.message.answer(
            f"Assalamu Aleykum\n{call.from_user.first_name}, Botimizga Xush Kelibsiz😊!\n\n"
            "Xatolar, Maslahatlar Uchun /support",
            reply_markup=await menu(lang='uz')
        )
    else:
        unsubscribed_channels += await Channel.get_all_channels_for_sbs_without_tg()

        # User still needs to subscribe
        keyboard = InlineKeyboardBuilder()
        for channel in unsubscribed_channels:
            keyboard.row(InlineKeyboardButton(
                text=channel.name,
                url=channel.url,
            ))
        keyboard.row(InlineKeyboardButton(
            text="Obuna bo'ldim ✅",
            callback_data=f"check_subscription"
        ))
        await call.message.edit_text(
            "❌ Siz hali ham bularga obuna bo'lmadingiz. Botni ishlatish uchun obuna bo'lishingizni so'raymiz 😇\n",
            reply_markup=keyboard.as_markup()
        )
        await call.answer()  # Acknowledge the callback


async def check_subscription_global(user_id: int, channel: str, is_telegram: bool) -> bool:
    """
    A global utility function to check if a username is subscribed to a specific channel.
    """
    try:
        if is_telegram:
            member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
            return member.status in [
                ChatMemberStatus.MEMBER,
                ChatMemberStatus.ADMINISTRATOR,
                ChatMemberStatus.CREATOR,
            ]
        else:
            return True
    except Exception as e:
        await notice_developer(message=f"#error: \nError checking subscription for {channel}: {e}")
        return False
