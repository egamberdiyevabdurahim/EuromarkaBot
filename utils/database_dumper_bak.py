import os
import subprocess

from aiogram.types import FSInputFile

# import asyncio

from database_config.config import (
    DEVELOPER_ID, DB_USER, DB_NAME, DB_HOST,
    DB_PORT, DB_PASS, GROUP_FOR_DUMP
)
from loader import bot
from utils.additions import BASE_PATH, tas_t

DUMP_DIR = BASE_PATH
DUMP_FILE = f"{DB_NAME}_backup.bak"
DUMP_PATH = os.path.join(DUMP_DIR, DUMP_FILE)


async def send_dump_to_telegram():
    if os.path.exists(DUMP_PATH):
        try:
            file = FSInputFile(DUMP_PATH, filename="backup.bak")
            await bot.send_document(
                chat_id=GROUP_FOR_DUMP,
                document=file,
                caption=(
                    "📦 *Database Backup*\n"
                    f"Database: `{DB_NAME}` | {tas_t().strftime('%Y-%m-%d %H:%M')}\n"
                    "✅ Successfully created and uploaded."
                ),
                parse_mode='Markdown',
                disable_notification=True
            )

            await bot.send_message(
                chat_id=DEVELOPER_ID,
                text=f"✅ Backup file sent to group successfully: {DUMP_FILE}"
            )

        except Exception as e:
            await bot.send_message(
                chat_id=DEVELOPER_ID,
                text=f"❌ Error while sending file to group:\n{e}"
            )

        finally:
            # Clean up local file
            os.remove(DUMP_PATH)


async def dump_and_send():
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

        # Send to Telegram
        await send_dump_to_telegram()

    except subprocess.CalledProcessError as e:
        await bot.send_message(
            chat_id=DEVELOPER_ID,
            text=f"❌ Backup process failed:\n{e}"
        )

    except Exception as e:
        await bot.send_message(
            chat_id=DEVELOPER_ID,
            text=f"⚠️ Unexpected error:\n{e}"
        )
