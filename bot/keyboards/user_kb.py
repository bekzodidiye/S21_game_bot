"""User keyboards."""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


def main_menu_kb(is_admin: bool = False) -> ReplyKeyboardMarkup:
    """Main menu keyboard."""
    builder = ReplyKeyboardBuilder()
    
    builder.row(
        KeyboardButton(text="🎮 Turnirlar"),
        KeyboardButton(text="👤 Profil")
    )
    builder.row(
        KeyboardButton(text="🏆 Reyting"),
        KeyboardButton(text="ℹ️ Yordam")
    )
    
    if is_admin:
        builder.row(KeyboardButton(text="⚙️ Admin Panel"))
    
    return builder.as_markup(resize_keyboard=True)


def game_types_kb() -> InlineKeyboardMarkup:
    """Game types keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🎯 PUBG Mobile", callback_data="game:pubg_mobile"),
        InlineKeyboardButton(text="⚔️ Mobile Legends", callback_data="game:mlbb")
    )
    builder.row(
        InlineKeyboardButton(text="⚽ eFootball", callback_data="game:efootball"),
        InlineKeyboardButton(text="🔫 Free Fire", callback_data="game:free_fire")
    )
    builder.row(
        InlineKeyboardButton(text="🏰 Clash Royale", callback_data="game:clash_royale"),
        InlineKeyboardButton(text="🎮 Boshqa", callback_data="game:other")
    )
    builder.row(InlineKeyboardButton(text="« Bekor qilish", callback_data="cancel"))
    
    return builder.as_markup()


def profile_kb() -> InlineKeyboardMarkup:
    """Profile actions keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="➕ O'yin ID qo'shish", callback_data="profile:add_game"),
        InlineKeyboardButton(text="📊 Statistika", callback_data="profile:stats")
    )
    builder.row(
        InlineKeyboardButton(text="🏆 Mening o'yinlarim", callback_data="profile:history"),
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back:main")
    )
    
    return builder.as_markup()


def tournaments_kb() -> InlineKeyboardMarkup:
    """Tournaments list keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="📋 Aktiv turnirlar", callback_data="tournaments:active")
    )
    builder.row(
        InlineKeyboardButton(text="✅ Yakunlangan", callback_data="tournaments:completed")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back:main")
    )
    
    return builder.as_markup()


def register_tournament_kb(event_id: int) -> InlineKeyboardMarkup:
    """Register for tournament keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="✅ Ro'yxatdan o'tish", callback_data=f"register:{event_id}")
    )
    builder.row(
        InlineKeyboardButton(text="📋 Ishtirokchilar", callback_data=f"participants:{event_id}"),
        InlineKeyboardButton(text="📜 Qoidalar", callback_data=f"rules:{event_id}")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="tournaments:active")
    )
    
    return builder.as_markup()


def cancel_kb() -> InlineKeyboardMarkup:
    """Cancel action keyboard."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")]
    ])
