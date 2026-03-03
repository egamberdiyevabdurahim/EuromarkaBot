import os
from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASS = os.getenv('DB_PASS')
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')

DB_CONFIG = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={DB_HOST},{DB_PORT};"
    f"DATABASE={DB_NAME};"
    f"UID={DB_USER};"
    f"PWD={DB_PASS};"
    # "PWD=01012008;"
    "TrustServerCertificate=yes"
)

TOKEN = os.getenv('TOKEN')

GROUP_ID = os.getenv('GROUP_ID')
GROUP_FOR_DUMP = os.getenv('GROUP_FOR_DUMP')

DEVELOPER_ID = os.getenv('DEVELOPER_ID')
ADMIN_ID = os.getenv('ADMIN_ID')

SENDER = os.getenv('SENDER')
SENDER_PASS = os.getenv('SENDER_PASS')
RECEIVER = os.getenv('RECEIVER')

PASSWORD_ZIP = os.getenv('PASSWORD_ZIP')
