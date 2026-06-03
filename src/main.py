import asyncio
import sys
from src.core.paths import init_dirs
from src.ui.telegram_bot import TelegramBot

async def main():
    # Initialize necessary directories
    init_dirs()
    
    print("--- Project Echo Telegram Bot ---")
    print("Make sure your .env file contains:")
    print(" - TELEGRAM_BOT_TOKEN")
    print(" - ALLOWED_USER_ID")
    print(" - GEMINI_API_KEY")
    print("---------------------------------")
    
    # Start the Telegram Bot
    bot = TelegramBot()
    # run() is a blocking call in python-telegram-bot
    bot.run()

if __name__ == "__main__":
    try:
        # main() now handles the blocking loop via bot.run()
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
