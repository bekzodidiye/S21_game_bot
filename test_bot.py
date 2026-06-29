"""Simple test to check if bot starts."""
import asyncio
from core.config import settings
from core.logger import logger

async def test():
    logger.info("Testing bot configuration...")
    logger.info(f"BOT_TOKEN: {settings.bot_token[:20]}...")
    logger.info(f"ADMIN_IDS: {settings.admin_ids_list}")
    logger.info("Config OK!")
    
    try:
        from aiogram import Bot
        bot = Bot(token=settings.bot_token)
        me = await bot.get_me()
        logger.success(f"Bot connected! @{me.username}")
        await bot.session.close()
    except Exception as e:
        logger.error(f"Bot connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test())
