from aiogram import types, Router, F

from loader import bot, User, _, Account
from utils.validator import vld

router = Router()


@router.message(F.chat.type == "supergroup")
async def handle_topic_message(message: types.Message):
    await vld(o=message, u=message.from_user)
    if message.is_topic_message:
        if message.message_thread_id == 2:
            author = message.from_user
            author_user = await User.get_data(chat_id=author.id, full=True)
            author_acc = await Account.get_data(idn=author_user.account)

            accounts = await Account.get_all()
            for acc in accounts:
                users = await User.get_by_account(account=acc.idn)
                for user in users:
                    try:
                        await bot.send_message(
                            chat_id=user.chat_id,
                            text=_(
                                "Message received from", locale=user.language
                            ) + f" -- <b>{author_acc.name}" + _(
                                " ", locale=user.language
                            ) + f"</b>\n\n«{message.text}»",
                            parse_mode="HTML"
                        )
                    except Exception:
                        pass
            await message.reply(text=_("Message sent") + " ✅")

        else:
            topic_id = message.message_thread_id
            author = message.from_user

            acc = await Account.get_all(ex=f"AND thread_id={topic_id}")
            users = await User.get_by_account(account=acc[0].idn)
            author_user = await User.get_data(chat_id=author.id, full=True)
            author_acc = await Account.get_data(idn=author_user.account)
            for user in users:
                try:
                    await bot.send_message(
                        chat_id=user.chat_id,
                        text=_("Message received from", locale=user.language)+f" -- <b>{author_acc.name}"+_(" ", locale=user.language)+f"</b>\n\n«{message.text}»",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass

            await message.reply(text=_("Message sent")+" ✅")
