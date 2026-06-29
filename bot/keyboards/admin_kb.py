"""Admin keyboards."""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def admin_panel_kb() -> InlineKeyboardMarkup:
    """Admin panel main keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🎮 Event boshqaruvi", callback_data="admin:events"),
        InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin:users_list")
    )
    builder.row(
        InlineKeyboardButton(text="🏆 Matchlar", callback_data="admin:matches"),
        InlineKeyboardButton(text="⚠️ Disputlar", callback_data="admin:disputes")
    )
    builder.row(
        InlineKeyboardButton(text="📢 Kanal sozlamalari", callback_data="admin:channels_info"),
        InlineKeyboardButton(text="📊 Statistika", callback_data="admin:stats")
    )
    builder.row(
        InlineKeyboardButton(text="📣 E'lon yuborish", callback_data="admin:broadcast_info"),
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back:main")
    )
    
    return builder.as_markup()


def event_management_kb() -> InlineKeyboardMarkup:
    """Event management keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="➕ Yangi event", callback_data="admin:event:create"),
        InlineKeyboardButton(text="📋 Barcha eventlar", callback_data="admin:event:list")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Admin panel", callback_data="admin:panel")
    )
    
    return builder.as_markup()


def event_format_kb() -> InlineKeyboardMarkup:
    """Event format selection keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🏆 Single Elimination", callback_data="format:single_elimination")
    )
    builder.row(
        InlineKeyboardButton(text="🏆🏆 Double Elimination", callback_data="format:double_elimination")
    )
    builder.row(
        InlineKeyboardButton(text="🔄 Round Robin", callback_data="format:round_robin")
    )
    builder.row(
        InlineKeyboardButton(text="📊 Group Stage", callback_data="format:group_stage")
    )
    builder.row(
        InlineKeyboardButton(text="🔀 Swiss", callback_data="format:swiss")
    )
    builder.row(
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")
    )
    
    return builder.as_markup()


def event_actions_kb(event_id: int, status: str) -> InlineKeyboardMarkup:
    """Event actions keyboard based on status."""
    builder = InlineKeyboardBuilder()
    
    if status == "registration":
        builder.row(
            InlineKeyboardButton(text="🚀 Turnirni boshlash", callback_data=f"admin:event:start:{event_id}")
        )
        builder.row(
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"admin:event:edit:{event_id}"),
            InlineKeyboardButton(text="🗑️ O'chirish", callback_data=f"admin:event:delete:{event_id}")
        )
    elif status == "ready":
        builder.row(
            InlineKeyboardButton(text="🎯 Bracket yaratish", callback_data=f"admin:event:bracket:{event_id}")
        )
    elif status == "in_progress":
        builder.row(
            InlineKeyboardButton(text="👁️ Bracket ko'rish", callback_data=f"admin:event:view_bracket:{event_id}"),
            InlineKeyboardButton(text="➡️ Keyingi raund", callback_data=f"admin:event:next_round:{event_id}")
        )
        builder.row(
            InlineKeyboardButton(text="🏁 Yakunlash", callback_data=f"admin:event:finish:{event_id}")
        )
    
    builder.row(
        InlineKeyboardButton(text="👥 Ishtirokchilar", callback_data=f"admin:event:participants:{event_id}")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin:event:list")
    )
    
    return builder.as_markup()


def user_management_kb(user_id: int) -> InlineKeyboardMarkup:
    """User management keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="👁️ Profil", callback_data=f"admin:user:view:{user_id}"),
        InlineKeyboardButton(text="📊 Statistika", callback_data=f"admin:user:stats:{user_id}")
    )
    builder.row(
        InlineKeyboardButton(text="⚠️ Ogohlantirish", callback_data=f"admin:user:warn:{user_id}"),
        InlineKeyboardButton(text="🚫 Ban", callback_data=f"admin:user:ban:{user_id}")
    )
    builder.row(
        InlineKeyboardButton(text="✅ Unban", callback_data=f"admin:user:unban:{user_id}")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin:users")
    )
    
    return builder.as_markup()


def confirm_action_kb(action: str, data: str) -> InlineKeyboardMarkup:
    """Confirm action keyboard."""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="✅ Ha", callback_data=f"confirm:{action}:{data}"),
        InlineKeyboardButton(text="❌ Yo'q", callback_data="cancel")
    )
    
    return builder.as_markup()
