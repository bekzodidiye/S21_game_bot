"""Main entry point for Gaming Club Bot."""
import asyncio
import sys
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from core.config import settings
from core.logger import logger
from core.database import init_db, close_db
from core.redis_client import redis_client

# Import handlers
from bot.handlers import start, user, admin, match


async def on_startup(bot: Bot):
    """Actions on bot startup."""
    logger.info("Starting Gaming Club Bot...")
    
    # Initialize database (skip if connection fails)
    try:
        await init_db()
        logger.success("Database initialized successfully")
    except Exception as e:
        logger.warning(f"Database connection failed: {e}")
        logger.info("Bot will run in limited mode (without database)")
    
    # Connect to Redis (skip if connection fails)
    try:
        await redis_client.connect()
        logger.success("Redis connected successfully")
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")
        logger.info("Bot will run without caching")
    
    # Notify admins
    for admin_id in settings.admin_ids_list:
        try:
            await bot.send_message(
                admin_id,
                "🤖 <b>Bot ishga tushdi!</b>\n\n"
                "Gaming Club Bot muvaffaqiyatly ishga tushirildi.\n\n"
                "⚠️ <i>Test rejimida (database va redis kerak bo'lsa Docker ishga tushiring)</i>",
                parse_mode=ParseMode.HTML
            )
        except Exception as e:
            logger.warning(f"Failed to notify admin {admin_id}: {e}")
    
    logger.success("Bot started successfully!")


async def on_shutdown(bot: Bot):
    """Actions on bot shutdown."""
    logger.info("Shutting down Gaming Club Bot...")
    
    # Notify admins
    for admin_id in settings.admin_ids_list:
        try:
            await bot.send_message(
                admin_id,
                "🛑 <b>Bot to'xtatildi</b>\n\n"
                "Gaming Club Bot to'xtatildi.",
                parse_mode=ParseMode.HTML
            )
        except Exception:
            pass
    
    # Close connections
    try:
        await close_db()
    except:
        pass
    
    try:
        await redis_client.close()
    except:
        pass
    
    logger.success("Bot shutdown complete")


async def main():
    """Main bot function."""
    # Initialize bot and dispatcher
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Register startup and shutdown handlers
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Register middlewares
    # dp.message.middleware(AuthMiddleware())
    # dp.message.middleware(SubscriptionMiddleware())
    # dp.callback_query.middleware(AuthMiddleware())
    # dp.callback_query.middleware(SubscriptionMiddleware())
    
    # Register routers
    dp.include_router(admin.router)  # Admin first for priority
    dp.include_router(match.router)  # Match handlers
    dp.include_router(user.router)
    dp.include_router(start.router)
    
    logger.info("Starting bot polling...")
    
    try:
        # Start polling
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types()
        )
    except Exception as e:
        logger.error(f"Bot stopped with error: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
