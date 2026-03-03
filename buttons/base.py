from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from loader import User, Account, Task0Type, Vilayet, _


async def skip_kb(l):
    kb = ReplyKeyboardMarkup(keyboard=[
        [
            KeyboardButton(text=_("Skip", locale=l))
        ]
    ], resize_keyboard=True)
    return kb


async def skip_bt(l):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=_("Skip", locale=l), callback_data='skip')
        ]
    ])
    return kb


async def back_bt(l, d='home'):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔙 " + _("Back", locale=l), callback_data=str(d))
        ]
    ])
    return kb


async def back_skip_bt(l, d='home'):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=_("Skip", locale=l), callback_data='skip')
        ],
        [
            InlineKeyboardButton(text="🔙 " + _("Back", locale=l), callback_data=str(d))
        ]
    ])
    return kb


async def confirmer_bt(l, typ=0):
    if typ==0:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text=_("Yes", locale=l), callback_data='yes'),
                InlineKeyboardButton(text=_("No", locale=l), callback_data='no')
            ]
        ])

    else:
        kb = ReplyKeyboardMarkup(keyboard=[
            [
                KeyboardButton(text=_("Yes", locale=l)),
                KeyboardButton(text=_("No", locale=l))
            ]
        ], resize_keyboard=True)
    return kb


async def confirm_bt(l):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=_("Yes", locale=l)+" ("+_("not required", locale=l)+")", callback_data='yes'),
            InlineKeyboardButton(text=_("Yes", locale=l) + " (" + _("required", locale=l) + ")", callback_data='yes_req')
        ],
        [
            InlineKeyboardButton(text=_("No", locale=l), callback_data='no')
        ]
    ])
    return kb


async def choose_language_bt():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="English 🇺🇲", callback_data='en')
        ],
        [
            InlineKeyboardButton(text="Русский 🇷🇺", callback_data='ru')
        ],
        [
            InlineKeyboardButton(text="O'zbek 🇺🇿", callback_data='uz')
        ],
        [
            InlineKeyboardButton(text="Azərbaycanca 🇦🇿", callback_data='az')
        ],
        [
            InlineKeyboardButton(text="Türkçe 🇹🇷", callback_data='tr')
        ]
    ])
    return kb


async def done_kb(l):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=_("Done", locale=l)+" ✅", callback_data='done')
        ]
    ])
    return kb


async def main_menu_kb(u: User, st_r: int=0):
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="🔄 "+_("Change language", locale=u.language), callback_data="change_language"))
    if u.role != 0:
        kb.row(InlineKeyboardButton(text=_("My tasks", locale=u.language), callback_data="my_tasks_1"))
    if u.role == 0:
        kb.row(InlineKeyboardButton(text=_("Given-up tasks", locale=u.language)+" 🏳️", callback_data="given-up_tasks_1"))
    kb.row(InlineKeyboardButton(text=_("Create client", locale=u.language), callback_data="kontra"))
    if u.role in (0,1,2):
        kb.row(InlineKeyboardButton(text=_("Create task", locale=u.language), callback_data="task_0"))
        kb.row(InlineKeyboardButton(text=_("View tasks", locale=u.language), callback_data="view_tasks_1"))
        kb.row(InlineKeyboardButton(text=_("View tasks(Interval)", locale=u.language), callback_data="view_tasks-int"))
        if u.role != 4:
            kb.row(InlineKeyboardButton(text=_("User management", locale=u.language), callback_data="user_management"))
    kb.row(InlineKeyboardButton(text=_("DailyReport", locale=u.language)+" 🗓", callback_data="create_daily_report"))
    kb.row(InlineKeyboardButton(text=_("LogOut", locale=u.language), callback_data="logout"))
    if u.role in (0, 1, 2):
        if st_r==0:
            kb.row(InlineKeyboardButton(text=_("Reload", locale=u.language) + " 🔁", callback_data="reload"))
        elif st_r==1:
            kb.row(InlineKeyboardButton(text=_("Reload", locale=u.language) + " ⏳", callback_data="nothing"))
        elif st_r==2:
            kb.row(InlineKeyboardButton(text=_("Reload", locale=u.language) + " ✅", callback_data="reload"))
    return kb.as_markup()


async def view_task_interval_kb(l):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=_("Today's", locale=l), callback_data="view_tasks-int+today")
        ],
        [
            InlineKeyboardButton(text=_("Yesterday's", locale=l), callback_data="view_tasks-int+yesterday")
        ],
        [
            InlineKeyboardButton(text=_("Week's", locale=l), callback_data="view_tasks-int+week")
        ],
        [
            InlineKeyboardButton(text=_("Month's", locale=l), callback_data="view_tasks-int+month")
        ],
        [
            InlineKeyboardButton(text=_("Year's", locale=l), callback_data="view_tasks-int+year")
        ],
        [
            InlineKeyboardButton(text=_("Manual", locale=l), callback_data="view_tasks-int+manual")
        ],
        [
            InlineKeyboardButton(text="🔙 "+_("Back", locale=l), callback_data="home")
        ]
    ])
    return kb


async def choosing_answerable_kb(u: User, reasoned_by=None, ticks=None):
    kb1, kb2, kb3 = InlineKeyboardBuilder(), InlineKeyboardBuilder(), InlineKeyboardBuilder()
    for_dry = set()
    # kb0.row(InlineKeyboardButton(text=_("For me", locale=u.language), callback_data=str(u.account)))

    async def add_users_to_kb(users, kb, emoji, role, ticks):
        for user in users:
            if user.role == role:
                access = True
                acc = await Account.get_data(idn=user.account)
                if reasoned_by is not None and reasoned_by==acc.idn or u.account==acc.idn:
                    access = False
                if acc.idn not in for_dry and access:
                    for_dry.add(acc.idn)
                    name = acc.name.split(' ')
                    if len(name) > 1:
                        name = f"{name[1]}.{name[0][:1]}"
                    kb.add(InlineKeyboardButton(
                        text=f"{'✅ ' if str(acc.idn) in ticks else ''}{emoji} {name}",
                        callback_data=f"{acc.idn}_{'0' if str(acc.idn) in ticks else '1'}-{result}"
                    ))

    ticks = ticks or []
    result = '+'.join(map(str, ticks))
    if u.head is None:
        ans1 = await User.get_all(ex="AND role = 1")
        await add_users_to_kb(ans1, kb1, "🤵‍♂️", role=1, ticks=ticks)

        ans2 = await User.get_all(ex="AND role = 2")
        await add_users_to_kb(ans2, kb2, "👨‍💼", role=2, ticks=ticks)

        if ans2:
            ans3 = await User.get_all(ex="AND role = 3")
            await add_users_to_kb(ans3, kb3, "👨‍🔧", role=3, ticks=ticks)

    elif u.role == 1:
        ans2 = await User.get_all(ex="AND role = 2")
        await add_users_to_kb(ans2, kb2, "👨‍💼", role=2, ticks=ticks)

        if ans2:
            ans3 = await User.get_all(ex="AND role = 3")
            await add_users_to_kb(ans3, kb3, "👨‍🔧", role=3, ticks=ticks)

    elif u.role == 2:
        ans3 = await User.get_by_head(head=u.account)
        await add_users_to_kb(ans3, kb3, "👨‍🔧", role=3, ticks=ticks)

    kb1.adjust(2)
    kb2.adjust(2)
    kb3.adjust(2)
    kb1.attach(kb2)
    kb1.attach(kb3)
    kb1.row(InlineKeyboardButton(
        text=_("Send" ,locale=u.language),
        callback_data=f"send_{result}"
    ))
    kb1.row(InlineKeyboardButton(
        text=_("Send all", locale=u.language),
        callback_data=f"all_{result}"
    ))

    return kb1.as_markup()


async def choosing_answerable2_kb(u: User, roles=list):
    kb1, kb2 = InlineKeyboardBuilder(), InlineKeyboardBuilder()
    for_dry = set()

    async def add_users_to_kb(users, kb, emoji, role):
        for user in users:
            if user.role == role and user.role in roles:
                if user.account not in for_dry:
                    for_dry.add(user.account)
                    acc = await Account.get_data(idn=user.account)
                    name = acc.name.split(' ')
                    if len(name) > 1:
                        name = f"{name[1]}.{name[0][:1]}"
                    kb.add(InlineKeyboardButton(text=f"{emoji} {name}", callback_data=str(acc.idn)))


    if u.head is None:
        ans1 = await User.get_all(ex='AND role = 1')
        await add_users_to_kb(ans1, kb1, "🤵‍♂️", role=1)

        if ans1:
            ans2 = await User.get_all(ex='AND role = 2')
            await add_users_to_kb(ans2, kb2, "👨‍💼", role=2)

    elif u.role == 1:
        ans2 = await User.get_all(ex='AND role = 2')
        await add_users_to_kb(ans2, kb2, "👨‍💼", role=2)

    kb2.adjust(2)
    kb1.adjust(2)
    kb1.attach(kb2)
    return kb1.as_markup()


async def task0_data_kb(
        u: User,
        current_tasks,
        total_pages,
        page=1,
        page_size=10
):
    markup = InlineKeyboardBuilder()
    page = int(page)

    for task in current_tasks:
        if task.confirmed or u.role != 3:
            markup.add(
                InlineKeyboardButton(
                    text=_("Get location", locale=u.language)+" ("+_("if available", locale=u.language)+") 📍",
                    callback_data=f"location_{task.cli_longitude}_{task.cli_latitude}_task0_{page}"
                ),
                InlineKeyboardButton(
                    text=_("Finish", locale=u.language)+" ✅",
                    callback_data=f"finish_task_{task.idn}_task0"
                ),
            )
        if u.role in (1,2):
            markup.add(
                InlineKeyboardButton(
                    text=_("Convert", locale=u.language)+" 🔄",
                    callback_data=f"convert_task_{task.idn}_task0"
                )
            )

        if u.role == 3 and task.confirmed:
            markup.add(
                InlineKeyboardButton(
                    text=_("Give up", locale=u.language)+" 🏳️",
                    callback_data=f"give-up_task_{task.idn}_task0"
                )
            )

        if not task.confirmed and u.role == 3:
            markup.add(
                InlineKeyboardButton(
                    text=_("Confirm data", locale=u.language) + " 📝",
                    callback_data=f"confirm_task_{task.idn}_task0"
                )
            )

    markup.adjust(1, 2)
    navigation_buttons = []
    if page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=f"page_{page - 1}_task0"
            )
        )
    navigation_buttons.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data='nothing'
        )
    )

    if page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=f"page_{page + 1}_task0"
            )
        )

    markup.row(*navigation_buttons)
    markup.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=u.language), callback_data='home'))

    return markup.as_markup()


async def task0_data_kb2(
        u: User,
        current_tasks,
        total_pages,
        page=1,
        page_size=10
):
    markup = InlineKeyboardBuilder()

    for task in current_tasks:
        markup.add(
            InlineKeyboardButton(
                text=_("Get location", locale=u.language)+" ("+_("if available", locale=u.language)+") 📍",
                callback_data=f"location_{task.cli_longitude}_{task.cli_latitude}_task0-2_{page}"
            ),
        )
        if u.role != 3:
            markup.add(
                InlineKeyboardButton(
                    text="✏️ "+_("Edit", locale=u.language),
                    callback_data=f"edit_task_{task.idn}"
                ),
                InlineKeyboardButton(
                    text="🗑 "+_("Delete", locale=u.language),
                    callback_data=f"delete_task_{task.idn}"
                ),
            )

    markup.adjust(1, 2)
    navigation_buttons = []
    if page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=f"page_{page - 1}_task0-2"
            )
        )
    navigation_buttons.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data='nothing'
        )
    )

    if page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=f"page_{page + 1}_task0-2"
            )
        )

    markup.row(*navigation_buttons)
    markup.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=u.language), callback_data='home'))

    return markup.as_markup()


async def task0_data_kb3(
        u: User,
        current_tasks,
        total_pages,
        page=1,
        page_size=10,
        start=None,
        end=None
):
    markup = InlineKeyboardBuilder()

    for task in current_tasks:
        markup.add(
            InlineKeyboardButton(
                text=_("Get location", locale=u.language)+" ("+_("if available", locale=u.language)+") 📍",
                callback_data=f"location_{task.cli_longitude}_{task.cli_latitude}_task0-2_{page}"
            ),
        )

    markup.adjust(1, 2)
    navigation_buttons = []
    if page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=f"page_{page - 1}_task0-3+{start}+{end}"
            )
        )
    navigation_buttons.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data='nothing'
        )
    )

    if page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=f"page_{page + 1}_task0-3+{start}+{end}"
            )
        )

    markup.row(*navigation_buttons)
    markup.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=u.language), callback_data='view_tasks-int'))

    return markup.as_markup()


async def task0_data_kb4(
        u: User,
        current_tasks,
        total_pages,
        page=1,
        page_size=10
):
    markup = InlineKeyboardBuilder()
    page = int(page)

    for task in current_tasks:
        markup.add(
            InlineKeyboardButton(
                text=_("Get location", locale=u.language)+" ("+_("if available", locale=u.language)+") 📍",
                callback_data=f"location_{task.cli_longitude}_{task.cli_latitude}_task0-4_{page}"
            )
        )
        markup.add(
            InlineKeyboardButton(
                text=_("Convert", locale=u.language)+" 🔄",
                callback_data=f"convert_task_{task.idn}_task0"
            )
        )

    markup.adjust(1)
    navigation_buttons = []
    if page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=f"page_{page - 1}_task0-4"
            )
        )
    navigation_buttons.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data='nothing'
        )
    )

    if page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=f"page_{page + 1}_task0-4"
            )
        )

    markup.row(*navigation_buttons)
    markup.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=u.language), callback_data='home'))

    return markup.as_markup()


async def task0_data_kb5(
        u: User,
        current_tasks,
        total_pages,
        page=1,
        page_size=10,
        start=None,
        end=None
):
    markup = InlineKeyboardBuilder()

    for task in current_tasks:
        markup.add(
            InlineKeyboardButton(
                text=_("Get location", locale=u.language)+" ("+_("if available", locale=u.language)+") 📍",
                callback_data=f"location_{task.cli_longitude}_{task.cli_latitude}_task0-2_{page}"
            ),
        )

    markup.adjust(1, 2)
    navigation_buttons = []
    if page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=f"page_{page - 1}_task0-5+{start}+{end}"
            )
        )
    navigation_buttons.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data='nothing'
        )
    )

    if page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=f"page_{page + 1}_task0-5+{start}+{end}"
            )
        )

    markup.row(*navigation_buttons)
    markup.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=u.language), callback_data='view_tasks-int'))

    return markup.as_markup()


async def user_mng_kb(u: User):
    kb = InlineKeyboardBuilder()

    if u.role == 0:
        kb.row(InlineKeyboardButton(text=_("Main sales director ", locale=u.language), callback_data="create_user_right-hand"))

    if u.role in (0, 1):
        kb.row(InlineKeyboardButton(text=_("Sales director", locale=u.language), callback_data="create_user_right-hands-hand"))

    if u.role in (0, 1, 2):
        kb.row(InlineKeyboardButton(text=_("Manager", locale=u.language), callback_data="create_user_employee"))
        kb.row(InlineKeyboardButton(text=_("Add access", locale=u.language), callback_data="add_access"))

    kb.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=u.language), callback_data='home'))

    return kb.as_markup()


async def task0_type_kb(l):
    kb = InlineKeyboardBuilder()

    datas = await Task0Type.get_all()
    for data in datas:
        kb.add(InlineKeyboardButton(text=data.name, callback_data=f"task0_type_{data.idn}"))

    kb.adjust(2)
    kb.row(InlineKeyboardButton(text=_("Other", locale=l)+"("+_("Add new", locale=l)+")", callback_data=f"create"))
    kb.row(InlineKeyboardButton(text="🔙 "+_("Back", locale=l), callback_data='home'))
    return kb.as_markup()


async def kontra_kb(
        l,
        text,
        current_clients,
        total_pages,
        start_index,
        from_no,
        page=1,
        page_size=10
):
    markup = InlineKeyboardBuilder()
    page = int(page)

    counter = start_index
    for client in current_clients:
        counter += 1
        markup.add(InlineKeyboardButton(text=f"{counter}",
                                        callback_data=f"{client.get('idn')}"))

    markup.adjust(5)

    navigation_buttons = []
    if page > 1:
        navigation_buttons.append(InlineKeyboardButton(text="⬅️",
                                                       callback_data=f"gap-{from_no}_{page - 1}_{text}"))
    navigation_buttons.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data='nothing'))
    if page < total_pages:
        navigation_buttons.append(InlineKeyboardButton(text="➡️",
                                                       callback_data=f"gap-{from_no}_{page + 1}_{text}"))

    markup.row(*navigation_buttons)
    return markup.as_markup()


async def vilayet_kb():
    kb = InlineKeyboardBuilder()

    datas = await Vilayet.get_all()
    for data in datas:
        kb.add(InlineKeyboardButton(text=data.name, callback_data=f"{data.idn}_{data.name}"))

    kb.adjust(2)
    return kb.as_markup()
