from aiogram.types.input_file import FSInputFile
from loader import bot, User
from utils.logger import error_logger


async def send_m(
        u,
        ms=None,
        rep_mark=None,
        img=None,
        vid=None,
        media_group=None,
        doc=None,
        with_input=None,
        prt=None,
        prs_mode=None,
        with_spoiler=None,
        txt_above=None,
        count=1
):
    """Function to send various types of media and text messages with retries on failure."""

    if isinstance(u, User):
        chat_id = u.chat_id
    else:
        chat_id = u.id

    user = await User.get_data(chat_id=chat_id)

    try:
        # Handle sending image
        if img:
            if with_input:
                img = FSInputFile(img)
            await bot.send_photo(
                photo=img,
                caption=ms,
                protect_content=prt,
                reply_markup=rep_mark,
                chat_id=chat_id,
                has_spoiler=with_spoiler,
                show_caption_above_media=txt_above
            )

        # Handle sending video
        elif vid:
            if with_input:
                vid = FSInputFile(vid)
            await bot.send_video(
                video=vid,
                caption=ms,
                protect_content=prt,
                reply_markup=rep_mark,
                chat_id=chat_id,
                has_spoiler=with_spoiler,
                show_caption_above_media=txt_above
            )

        # Handle sending document
        elif doc:
            if with_input:
                doc = FSInputFile(doc)
            await bot.send_document(
                document=doc,
                caption=ms,
                protect_content=prt,
                reply_markup=rep_mark,
                chat_id=chat_id
            )

        # Handle sending media group
        elif media_group:
            try:
                if rep_mark:
                    # Send the media group with a caption and reply markup
                    await bot.send_media_group(media=media_group, protect_content=prt, chat_id=chat_id)
                    if ms:
                        await bot.send_message(chat_id=chat_id, text=ms, reply_markup=rep_mark, protect_content=prt)
                else:
                    # Send the media group without reply markup
                    if ms:
                        media_group[0].caption = ms
                    await bot.send_media_group(media=media_group, protect_content=prt, chat_id=chat_id)
            except Exception as e:
                await error_logger(u_idn=user.idn, description=f"Error sending media group: {str(e)}",
                                   error_pl="send_media_group")
                return None

        # Handle sending plain text obj
        elif ms:
            await bot.send_message(
                chat_id=chat_id,
                text=ms,
                protect_content=prt,
                reply_markup=rep_mark
            )

    except Exception as e:
        if count < 3:
            await send_m(u, ms, rep_mark, img, vid, media_group,
                         doc, with_input, prt, prs_mode, with_spoiler,
                         txt_above, count + 1
                         )
        else:
            await error_logger(u_idn=user.idn, description=f"Error sending message after retries: {str(e)}",
                               error_pl="send_message")
            return None
