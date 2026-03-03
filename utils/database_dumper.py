import os
import subprocess
import pyzipper

from aiogram.types import FSInputFile

from database_config.config import (
    DEVELOPER_ID, DB_USER, DB_NAME, DB_HOST,
    DB_PORT, DB_PASS, GROUP_FOR_DUMP, PASSWORD_ZIP
)
from loader import bot
from utils.additions import BASE_PATH, tas_t


DUMP_DIR = BASE_PATH
DUMP_FILE = f"{DB_NAME}_backup.bak"
DUMP_PATH = os.path.join(DUMP_DIR, DUMP_FILE)
ZIP_PATH = DUMP_PATH + ".zip"

PASSWORD = PASSWORD_ZIP


async def zip_backup():
    """Create AES-256 encrypted ZIP from the .bak file."""

    with pyzipper.AESZipFile(
        ZIP_PATH,
        'w',
        compression=pyzipper.ZIP_DEFLATED,
        encryption=pyzipper.WZ_AES
    ) as zipf:
        zipf.setpassword(PASSWORD.encode())

        with open(DUMP_PATH, "rb") as f:
            zipf.writestr(DUMP_FILE, f.read())


async def send_dump_to_telegram():
    """Send encrypted ZIP backup to a Telegram group."""

    if os.path.exists(ZIP_PATH):
        try:
            file = FSInputFile(ZIP_PATH, filename=f"{DB_NAME}_backup.zip")

            await bot.send_document(
                chat_id=GROUP_FOR_DUMP,
                document=file,
                caption=(
                    "📦 *Encrypted Database Backup*\n"
                    f"Database: `{DB_NAME}` | {tas_t().strftime('%Y-%m-%d %H:%M')}\n"
                    "🔐 AES-256 Encrypted ZIP\n"
                    f"🔑 Password: `{PASSWORD}`\n"
                    "✅ Backup created, encrypted and uploaded."
                ),
                parse_mode='Markdown',
                disable_notification=True
            )

            await bot.send_message(
                chat_id=DEVELOPER_ID,
                text=(f"✅ <b>Encrypted backup sent successfully:</b> {os.path.basename(ZIP_PATH)}\n"
                      "🔐 AES-256 Encrypted ZIP\n"
                      f"🔑 Password: <code>{PASSWORD}</code>"),
                parse_mode='HTML'
            )

        except Exception as e:
            await bot.send_message(
                chat_id=DEVELOPER_ID,
                text=f"❌ Error while sending encrypted ZIP:\n{e}"
            )

        finally:
            # Clean up files
            if os.path.exists(DUMP_PATH):
                os.remove(DUMP_PATH)
            if os.path.exists(ZIP_PATH):
                os.remove(ZIP_PATH)


async def dump_and_send():
    """Create SQL backup, encrypt it, and send to Telegram."""

    try:
        os.makedirs(DUMP_DIR, exist_ok=True)

        backup_sql = (
            f"BACKUP DATABASE [{DB_NAME}] TO DISK = '{DUMP_PATH}' "
            f"WITH FORMAT, MEDIANAME = 'SqlServerDump', NAME = 'Full Backup of {DB_NAME}';"
        )

        cmd = [
            'sqlcmd',
            '-S', f"{DB_HOST},{DB_PORT}",
            '-U', DB_USER,
            '-P', DB_PASS,
            '-Q', backup_sql
        ]

        subprocess.run(cmd, check=True)

        await zip_backup()
        await send_dump_to_telegram()

    except subprocess.CalledProcessError as e:
        await bot.send_message(
            chat_id=DEVELOPER_ID,
            text=f"❌ SQL backup failed:\n{e}"
        )

    except Exception as e:
        await bot.send_message(
            chat_id=DEVELOPER_ID,
            text=f"⚠️ Unexpected error:\n{e}"
        )
