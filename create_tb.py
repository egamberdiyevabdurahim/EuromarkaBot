import asyncio

from loader import User, History, Errors, Task0, Task0Type

asyncio.run(User.create_table())
asyncio.run(History.create_table())
asyncio.run(Errors.create_table())
asyncio.run(Task0.create_table())
asyncio.run(Task0Type.create_table())
