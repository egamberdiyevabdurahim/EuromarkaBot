from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext

from buttons.base import choose_language_bt
from filters.role import RoleFilter
from loader import _, bot
from main import start_command
from states.base import ChangeLanguageSt
from utils.validator import vld

router = Router()


@router.callback_query(F.data == 'change_language', RoleFilter([0, 1, 2, 3, 4]))
async def change_language_start(call: types.CallbackQuery | types.Message, state: FSMContext):
    await vld(o=call, u=call.from_user, delete=True)

    await bot.send_message(
        chat_id=call.from_user.id,
        text=_("Choose") + ":",
        reply_markup=await choose_language_bt()
    )
    await state.set_state(ChangeLanguageSt.lang)


@router.callback_query(ChangeLanguageSt.lang, RoleFilter([0, 1, 2, 3, 4]))
async def change_language_confirm(call: types.CallbackQuery, state: FSMContext):
    u = await vld(o=call, u=call.from_user, delete=True)

    valid_langs = {'uz', 'ru', 'en', 'az', 'tr'}
    new_lang = call.data

    if new_lang in valid_langs:
        await u.column_updater(
            chat_id=call.from_user.id,
            col_name='language',
            data=new_lang
        )
        await call.message.answer(
            text=_("You have successfully changed your language", locale=new_lang) + " ✅"
        )
    else:
        current_lang = call.from_user.language_code or 'en'
        await call.message.answer(
            text=_("Something went wrong", locale=current_lang) + " ⚠️"
        )

    await state.clear()
    await start_command(
        message=call.message,
        state=state,
        user=call.from_user
    )
