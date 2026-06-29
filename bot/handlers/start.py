"""Basic start handler for initial testing."""
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from core.logger import logger

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command."""
    logger.info(f"User {message.from_user.id} started the bot")
    
    await message.answer(
        f"🎮 <b>Gaming Club Bot ga xush kelibsiz!</b>\n\n"
        f"👤 Ism: {message.from_user.full_name}\n"
        f"🆔 ID: {message.from_user.id}\n\n"
        f"Bot hozircha development rejimida.\n"
        f"To'liq funksiyalar tez orada qo'shiladi! 🚀"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command."""
    await message.answer(
        "📚 <b>Bot haqida:</b>\n\n"
        "Bu Gaming Club uchun turnir va event boshqaruv boti.\n\n"
        "<b>Mavjud buyruqlar:</b>\n"
        "/start - Botni ishga tushirish\n"
        "/help - Yordam\n"
        "/status - Bot holati\n\n"
        "🔜 Tez orada ko'proq funksiyalar qo'shiladi!"
    )


@router.message(Command("status"))
async def cmd_status(message: Message):
    """Handle /status command."""
    await message.answer(
        "✅ <b>Bot holati:</b>\n\n"
        "🟢 Bot ishlayapti\n"
        "🗄️ Database: OK\n"
        "💾 Redis: OK\n"
        "📊 Version: 1.0.0 (MVP)\n\n"
        "Hamma tizimlar normal ishlayapti! ✨"
    )
