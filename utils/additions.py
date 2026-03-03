import os
from datetime import datetime, timedelta
from dateutil import tz


PATTERN = r"^\+?[\d\s]{10,15}$"

ADMIN_LINK = "@MasterPhoneAdmin"
ADMIN_EMAIL = "egamberdiyevabdurahim@gmail.com"

# Setting the base path
BASE_PATH = os.path.dirname(__file__)


def tas_t():
    tashkent = tz.gettz('Asia/Tashkent')
    return datetime.now(tz=tashkent) - timedelta(hours=1)