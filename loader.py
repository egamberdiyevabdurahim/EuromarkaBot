from aiogram.utils.i18n import I18n
from aiogram import Dispatcher, Bot
from aiogram.fsm.storage.memory import MemoryStorage

from database_config.config import TOKEN
from models.account import AccountModel
from models.daily_report import DailyReportModel
from models.errors import ErrorsModel
from models.history import HistoryModel
from models.kontra import KontraModel
from models.task_0 import Task0Model
from models.task_0_type import Task0TypeModel
from models.user import UserModel
from models.vilayet import VilayetModel

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

i18n = I18n(path="locales", default_locale="en", domain="lang")
_ = i18n.gettext


Account = AccountModel
User = UserModel
History = HistoryModel
Errors = ErrorsModel
Task0 = Task0Model
Task0Type = Task0TypeModel
Kontra = KontraModel
Vilayet = VilayetModel
DailyReport = DailyReportModel
