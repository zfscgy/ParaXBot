"""
Simple Telegram Bot with Send Function
Captures user IDs when they use /start command and provides a send function
"""
from dotenv import load_dotenv

load_dotenv()

from pathlib import Path
import asyncio
import logging
from typing import Set
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from telegram_bot.constants import Texts

import background

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class Configs:
    data_path = Path(".data/telegram_bot")
    users_file = data_path / "users.txt"

Configs.data_path.mkdir(parents=True, exist_ok=True)

# Store user IDs who have started the bot
def read_user_ids():
    if Configs.users_file.is_file():
        with open(Configs.users_file, "r") as f:
            return set(int(line.strip()) for line in f.readlines())
    else:
        return set()

user_ids = read_user_ids()

def save_user_ids(user_ids: Set[int]):
    with open(Configs.users_file, "w") as f:
        for user_id in user_ids:
            f.write(f"{user_id}\n")



# Global bot application instance
bot_app: Application = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command - register user ID"""
    user_id = update.effective_user.id
    user_ids.add(user_id)
    save_user_ids(user_ids)
    
    username = update.effective_user.first_name or "User"
    logger.info(f"User {username} (ID: {user_id}) started the bot")
    
    await update.message.reply_text(Texts.introduction.format(username=username))


async def send(message: str, user_id: int = None) -> bool:
    """
    Send a message to user(s)
    
    Args:
        message: The message string to send
        user_id: Specific user ID to send to. If None, sends to all registered users
        
    Returns:
        bool: True if at least one message was sent successfully
    """
    # if not user_ids:
    #     logger.warning("No users have started the bot yet. No messages sent.")
    #     return False
    
    # Determine which users to send to
    target_users = [user_id] if user_id else list(user_ids)
    
    success_count = 0
    for uid in target_users:
        try:
            await bot_app.bot.send_message(chat_id=uid, text=message)
            logger.info(f"Message sent to user {uid}")
            success_count += 1
        except Exception as e:
            logger.error(f"Failed to send message to user {uid}: {e}")
    
    return success_count > 0


def send_sync(message: str, user_id: int = None) -> bool:
    """
    Synchronous wrapper for send function
    
    Args:
        message: The message string to send
        user_id: Specific user ID to send to. If None, sends to all registered users
        
    Returns:
        bool: True if at least one message was sent successfully
    """
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is already running, create a task
            future = asyncio.ensure_future(send(message, user_id))
            return True
        else:
            # If no loop is running, run it
            return loop.run_until_complete(send(message, user_id))
    except Exception as e:
        logger.error(f"Error in send_sync: {e}")
        return False


background.send = send_sync

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(Texts.introduction.format(update.effective_user.first_name or "User"))

async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await background.send_summary(user_id=update.effective_user.id)

def run_bot(token: str) -> None:
    """
    Run the Telegram bot
    
    Args:
        token: Your Telegram Bot API token from @BotFather
    """
    global bot_app
    
    # Create the Application
    bot_app = Application.builder().token(token).build()
    
    # Add command handlers
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("help", help_command))
    bot_app.add_handler(CommandHandler("summary", summary_command))
    
    logger.info("Bot is starting...")
    logger.info("Press Ctrl+C to stop")
    
    # Run the bot
    bot_app.run_polling(allowed_updates=Update.ALL_TYPES)
