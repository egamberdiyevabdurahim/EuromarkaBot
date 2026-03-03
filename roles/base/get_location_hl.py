from aiogram import types, Router, F

from filters.role import RoleFilter
from utils.validator import vld

from loader import _

router = Router()


@router.callback_query(F.data.startswith('location_'), RoleFilter([0,1,2,3,4]))
async def get_location_callback(call: types.CallbackQuery):
    u = await vld(o=call, u=call.from_user)

    a, longitude, latitude, type_data, type_page = call.data.split("_")

    if longitude == 'None' or latitude == 'None':
        await call.message.answer(_("Location is not available")+" ❗️")

    else:
        await call.message.answer_location(
            longitude=float(longitude),
            latitude=float(latitude),
            protect_content=True if u.role != 0 else False
        )
