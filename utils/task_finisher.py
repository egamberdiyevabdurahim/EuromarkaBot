from datetime import datetime

from loader import Task0


async def task_finisher():
    tasks = await Task0.get_all(ex='AND status = 0')
    for task in tasks:
        if task.deadline:
            if task.deadline < datetime.now():
                await Task0.column_updater(
                    idn=task.idn,
                    col_name='status',
                    data=2
                )
                await Task0.column_updater(
                    idn=task.idn,
                    col_name='send_sms',
                    data=1
                )
