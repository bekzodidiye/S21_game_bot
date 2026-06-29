#!/usr/bin/env python3
"""Simple bot runner with detailed error reporting."""
import sys
import asyncio
import traceback

print("=" * 60)
print("GAMING CLUB BOT - STARTING...")
print("=" * 60)

try:
    print("\n1. Loading configuration...")
    from core.config import settings
    print(f"   ✓ BOT_TOKEN: {settings.bot_token[:20]}...")
    print(f"   ✓ ADMIN_IDS: {settings.admin_ids_list}")
    
    print("\n2. Loading logger...")
    from core.logger import logger
    logger.info("Logger initialized")
    
    print("\n3. Loading aiogram...")
    from aiogram import Bot, Dispatcher
    from aiogram.enums import ParseMode
    from aiogram.client.default import DefaultBotProperties
    
    print("\n4. Loading handlers...")
    from bot.handlers import start, user, admin, match
    print("   ✓ All handlers loaded")
    
    print("\n5. Creating bot instance...")
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    print("   ✓ Bot created")
    
    print("\n6. Creating dispatcher...")
    dp = Dispatcher()
    
    print("\n7. Registering handlers...")
    dp.include_router(admin.router)
    dp.include_router(match.router)
    dp.include_router(user.router)
    dp.include_router(start.router)
    print("   ✓ Handlers registered")
    
    print("\n8. Starting bot...")
    print("=" * 60)
    print("BOT IS RUNNING! Press Ctrl+C to stop.")
    print("=" * 60)
    print()
    
    async def main():
        logger.info("Bot polling started...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    
    asyncio.run(main())
    
except KeyboardInterrupt:
    print("\n\n✓ Bot stopped by user")
    sys.exit(0)
except Exception as e:
    print("\n\n" + "=" * 60)
    print("ERROR OCCURRED:")
    print("=" * 60)
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {str(e)}")
    print("\nFull traceback:")
    print("-" * 60)
    traceback.print_exc()
    print("=" * 60)
    sys.exit(1)
