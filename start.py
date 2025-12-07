from pathlib import Path
import dotenv
import os
import threading


from telegram_bot.run_bot import run_bot
from background import background_loop

import asyncio

dotenv.load_dotenv()


Path(".data").mkdir(parents=True, exist_ok=True)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


async def main():
    await asyncio.gather(
        background_loop(),
        asyncio.to_thread(run_bot, TELEGRAM_BOT_TOKEN)
    )


if __name__ == "__main__":
    asyncio.run(main())
