"""User handlers."""
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.user_kb import main_menu_kb, game_types_kb, profile_kb, tournaments_kb, register_tournament_kb
from bot.states.user_states import ProfileStates
from bot.utils.storage import storage
from core.config import settings
from core.logger import logger

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command."""
    user_id = message.from_user.id
    username = message.from_user.username
    full_name = message.from_user.full_name
    is_admin = user_id in settings.admin_ids_list
    
    # Get or create user
    user = storage.get_or_create_user(user_id, username, full_name, is_admin)
    
    logger.info(f"User {user_id} ({full_name}) started the bot")
    
    welcome_text = (
        f"🎮 <b>Gaming Club Bot ga xush kelibsiz!</b>\n\n"
        f"👤 <b>Ism:</b> {full_name}\n"
        f"🆔 <b>ID:</b> {user_id}\n"
        f"⭐ <b>ELO:</b> {user.elo_score}\n\n"
    )
    
    if is_admin:
        welcome_text += "👑 <b>Sizda admin huquqlari bor!</b>\n\n"
    
    welcome_text += (
        "📱 <b>Quyidagi menyudan tanlang:</b>\n"
        "• 🎮 Turnirlar - Aktiv va kelayotgan turnirlar\n"
        "• 👤 Profil - O'yin ID larini qo'shing\n"
        "• 🏆 Reyting - Top o'yinchilar\n"
    )
    
    if is_admin:
        welcome_text += "• ⚙️ Admin Panel - Bot boshqaruvi\n"
    
    await message.answer(
        welcome_text,
        reply_markup=main_menu_kb(is_admin)
    )


@router.message(F.text == "👤 Profil")
async def show_profile(message: Message):
    """Show user profile."""
    user = storage.get_user(message.from_user.id)
    
    if not user:
        await message.answer("❌ Profil topilmadi. /start bosing.")
        return
    
    profile_text = (
        f"👤 <b>Sizning profilingiz</b>\n\n"
        f"📛 <b>Ism:</b> {user.full_name}\n"
        f"🆔 <b>ID:</b> {user.telegram_id}\n"
        f"⭐ <b>ELO:</b> {user.elo_score}\n"
        f"📅 <b>Ro'yxatdan:</b> {user.created_at.strftime('%d.%m.%Y')}\n\n"
    )
    
    if user.game_profiles:
        profile_text += "<b>🎮 O'yin profillari:</b>\n"
        game_names = {
            "pubg_mobile": "🎯 PUBG Mobile",
            "mlbb": "⚔️ Mobile Legends",
            "efootball": "⚽ eFootball",
            "free_fire": "🔫 Free Fire",
            "clash_royale": "🏰 Clash Royale",
            "other": "🎮 Boshqa"
        }
        for game_type, game_id in user.game_profiles.items():
            game_name = game_names.get(game_type, game_type)
            profile_text += f"  • {game_name}: <code>{game_id}</code>\n"
    else:
        profile_text += "⚠️ <i>Hali o'yin profillari qo'shilmagan</i>\n"
    
    await message.answer(profile_text, reply_markup=profile_kb())


@router.callback_query(F.data == "profile:add_game")
async def add_game_profile(callback: CallbackQuery, state: FSMContext):
    """Start adding game profile."""
    await callback.message.edit_text(
        "🎮 <b>O'yin turini tanlang:</b>\n\n"
        "O'yin ID si - bu o'yindagi sizning unique identifikatoringiz.\n"
        "Masalan, PUBG Mobile da bu sizning Player ID ingiz.",
        reply_markup=game_types_kb()
    )
    await state.set_state(ProfileStates.waiting_for_game_id)
    await callback.answer()


@router.callback_query(F.data.startswith("game:"))
async def select_game_type(callback: CallbackQuery, state: FSMContext):
    """Select game type."""
    game_type = callback.data.split(":")[1]
    
    game_names = {
        "pubg_mobile": "🎯 PUBG Mobile",
        "mlbb": "⚔️ Mobile Legends",
        "efootball": "⚽ eFootball",
        "free_fire": "🔫 Free Fire",
        "clash_royale": "🏰 Clash Royale",
        "other": "🎮 Boshqa o'yin"
    }
    
    game_instructions = {
        "pubg_mobile": "PUBG Mobile Player ID ni kiriting (masalan: 5123456789)",
        "mlbb": "Mobile Legends ID va Server ni kiriting (masalan: 123456789 (1234))",
        "efootball": "eFootball Konami ID ni kiriting",
        "free_fire": "Free Fire ID ni kiriting",
        "clash_royale": "Clash Royale Player Tag ni kiriting (masalan: #ABC123)",
        "other": "O'yin ID ni kiriting"
    }
    
    await state.update_data(game_type=game_type)
    await callback.message.edit_text(
        f"<b>{game_names[game_type]}</b>\n\n"
        f"📝 {game_instructions.get(game_type, 'ID ni kiriting')}:"
    )
    await callback.answer()


@router.message(ProfileStates.waiting_for_game_id)
async def save_game_id(message: Message, state: FSMContext):
    """Save game ID."""
    data = await state.get_data()
    game_type = data.get("game_type")
    game_id = message.text.strip()
    
    if not game_id:
        await message.answer("❌ ID bo'sh bo'lishi mumkin emas. Qaytadan kiriting:")
        return
    
    # Save to storage
    storage.add_game_profile(message.from_user.id, game_type, game_id)
    
    await message.answer(
        f"✅ <b>O'yin profili qo'shildi!</b>\n\n"
        f"ID: <code>{game_id}</code>\n\n"
        f"Endi turnilarda qatnashishingiz mumkin!",
        reply_markup=profile_kb()
    )
    await state.clear()


@router.message(F.text == "🎮 Turnirlar")
async def show_tournaments(message: Message):
    """Show tournaments."""
    await message.answer(
        "🎮 <b>Turnirlar bo'limi</b>\n\n"
        "Quyidagi kategoriyalardan birini tanlang:",
        reply_markup=tournaments_kb()
    )


@router.callback_query(F.data == "tournaments:active")
async def show_active_tournaments(callback: CallbackQuery):
    """Show active tournaments."""
    events = storage.get_active_events()
    
    if not events:
        await callback.message.edit_text(
            "📭 <b>Hozirda aktiv turnirlar yo'q</b>\n\n"
            "Yangi turnirlar tez orada e'lon qilinadi!",
            reply_markup=tournaments_kb()
        )
        await callback.answer()
        return
    
    text = "🎮 <b>Aktiv turnirlar:</b>\n\n"
    
    for event in events:
        participants_count = len(event.participants)
        text += (
            f"🏆 <b>{event.title}</b>\n"
            f"🎮 O'yin: {event.game_type.replace('_', ' ').title()}\n"
            f"📊 Format: {event.format.replace('_', ' ').title()}\n"
            f"👥 Ishtirokchilar: {participants_count}/{event.max_participants}\n"
        )
        if event.prize:
            text += f"💰 Sovrin: {event.prize}\n"
        text += f"\n/event_{event.id} - Batafsil\n\n"
    
    await callback.message.edit_text(text, reply_markup=tournaments_kb())
    await callback.answer()


@router.callback_query(F.data == "tournaments:completed")
async def show_completed_tournaments(callback: CallbackQuery):
    """Show completed tournaments."""
    all_events = storage.get_all_events()
    completed = [e for e in all_events if e.status == "completed"]
    
    if not completed:
        await callback.message.edit_text(
            "📭 <b>Yakunlangan turnirlar yo'q</b>\n\n"
            "Hali birorta turnir tugamagan.",
            reply_markup=tournaments_kb()
        )
        await callback.answer()
        return
    
    text = "✅ <b>Yakunlangan turnirlar:</b>\n\n"
    
    for event in completed:
        text += f"🏆 <b>{event.title}</b>\n"
        text += f"📊 Status: Yakunlandi\n"
        
        # Show winners if available
        if hasattr(event, 'first_place_id') and event.first_place_id:
            winner = storage.get_user(event.first_place_id)
            if winner:
                text += f"🥇 G'olib: {winner.full_name}\n"
        
        text += f"/event_{event.id}\n\n"
    
    await callback.message.edit_text(text, reply_markup=tournaments_kb())
    await callback.answer()


@router.callback_query(F.data == "profile:stats")
async def show_profile_stats(callback: CallbackQuery):
    """Show detailed user statistics."""
    user = storage.get_user(callback.from_user.id)
    
    if not user:
        await callback.answer("❌ Profil topilmadi", show_alert=True)
        return
    
    # Calculate stats
    matches = storage.get_user_matches(user.telegram_id)
    total_matches = len(matches)
    wins = len([m for m in matches if m.winner_id == user.telegram_id])
    losses = total_matches - wins
    win_rate = round((wins / total_matches * 100) if total_matches > 0 else 0, 1)
    
    text = (
        f"📊 <b>Statistika - {user.full_name}</b>\n\n"
        f"⭐ <b>ELO Reyting:</b> {user.elo_score}\n"
        f"🏅 <b>Liga:</b> {user.elo_score // 200 * 200}-{(user.elo_score // 200 + 1) * 200}\n\n"
        f"🎮 <b>O'yinlar:</b>\n"
        f"  • Jami: {total_matches}\n"
        f"  • G'alabalar: {wins} 🏆\n"
        f"  • Mag'lubiyatlar: {losses} ❌\n"
        f"  • Win Rate: {win_rate}%\n\n"
        f"📈 <b>O'yin profillari:</b> {len(user.game_profiles)}\n"
    )
    
    await callback.message.edit_text(text, reply_markup=profile_kb())
    await callback.answer()


@router.callback_query(F.data == "profile:history")
async def show_match_history(callback: CallbackQuery):
    """Show user's match history."""
    user = storage.get_user(callback.from_user.id)
    
    if not user:
        await callback.answer("❌ Profil topilmadi", show_alert=True)
        return
    
    matches = storage.get_user_matches(user.telegram_id)
    
    if not matches:
        await callback.message.edit_text(
            "📭 <b>O'yinlar tarixi bo'sh</b>\n\n"
            "Siz hali birorta matchda o'ynamagansiz.",
            reply_markup=profile_kb()
        )
        await callback.answer()
        return
    
    text = f"🎮 <b>Mening o'yinlarim ({len(matches)})</b>\n\n"
    
    # Show last 10 matches
    for match in matches[-10:]:
        event = storage.get_event(match.event_id)
        opponent_id = match.player2_id if match.player1_id == user.telegram_id else match.player1_id
        opponent = storage.get_user(opponent_id) if opponent_id else None
        
        if match.status == "completed":
            won = match.winner_id == user.telegram_id
            result_icon = "🏆" if won else "❌"
            text += f"{result_icon} vs {opponent.full_name if opponent else 'Unknown'}\n"
            text += f"   {match.player1_score}-{match.player2_score} | {event.title if event else 'Unknown'}\n\n"
        else:
            text += f"⏳ vs {opponent.full_name if opponent else 'Unknown'}\n"
            text += f"   Status: {match.status} | /match_{match.id}\n\n"
    
    await callback.message.edit_text(text, reply_markup=profile_kb())
    await callback.answer()


@router.message(F.text.startswith("/event_"))
async def show_event_details(message: Message):
    """Show event details."""
    try:
        event_id = int(message.text.split("_")[1])
    except:
        await message.answer("❌ Noto'g'ri event ID")
        return
    
    event = storage.get_event(event_id)
    if not event:
        await message.answer("❌ Turnir topilmadi")
        return
    
    user_id = message.from_user.id
    user = storage.get_user(user_id)
    
    # Check if user has game profile for this game
    has_game_profile = user and event.game_type in user.game_profiles
    is_registered = user_id in event.participants
    
    text = (
        f"🏆 <b>{event.title}</b>\n\n"
        f"🎮 <b>O'yin:</b> {event.game_type.replace('_', ' ').title()}\n"
        f"📊 <b>Format:</b> {event.format.replace('_', ' ').title()}\n"
        f"👥 <b>Ishtirokchilar:</b> {len(event.participants)}/{event.max_participants}\n"
    )
    
    if event.prize:
        text += f"💰 <b>Sovrin:</b> {event.prize}\n"
    
    if event.start_time:
        text += f"📅 <b>Boshlanish:</b> {event.start_time.strftime('%d.%m.%Y %H:%M')}\n"
    
    text += f"\n📋 <b>Holat:</b> {event.status.title()}\n\n"
    
    if is_registered:
        text += "✅ <b>Siz ro'yxatdan o'tgansiz!</b>"
    elif not has_game_profile:
        text += "⚠️ <b>Ro'yxatdan o'tish uchun profilingizga o'yin ID qo'shing!</b>\n/start → Profil"
    elif len(event.participants) >= event.max_participants:
        text += "❌ <b>Turnir to'lgan</b>"
    else:
        text += "✅ <b>Ro'yxatdan o'tish ochiq!</b>"
    
    await message.answer(text, reply_markup=register_tournament_kb(event_id))


@router.callback_query(F.data.startswith("register:"))
async def register_for_tournament(callback: CallbackQuery):
    """Register for tournament."""
    event_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    event = storage.get_event(event_id)
    user = storage.get_user(user_id)
    
    if not event:
        await callback.answer("❌ Turnir topilmadi", show_alert=True)
        return
    
    if not user or event.game_type not in user.game_profiles:
        await callback.answer(
            "❌ Avval profilingizga o'yin ID qo'shing!",
            show_alert=True
        )
        return
    
    if user_id in event.participants:
        await callback.answer("ℹ️ Siz allaqachon ro'yxatdan o'tgansiz!", show_alert=True)
        return
    
    if storage.register_participant(event_id, user_id):
        await callback.answer("✅ Ro'yxatdan muvaffaqiyatli o'tdingiz!", show_alert=True)
        
        # Update message
        await callback.message.edit_text(
            f"✅ <b>Ro'yxatdan o'tdingiz!</b>\n\n"
            f"🏆 Turnir: {event.title}\n"
            f"👥 Ishtirokchilar: {len(event.participants)}/{event.max_participants}\n\n"
            f"Turnir boshlanishidan oldin sizga xabar beriladi!",
            reply_markup=register_tournament_kb(event_id)
        )
    else:
        await callback.answer("❌ Ro'yxatdan o'tishda xatolik", show_alert=True)


@router.message(F.text == "🏆 Reyting")
async def show_leaderboard(message: Message):
    """Show leaderboard."""
    top_users = storage.get_leaderboard(10)
    
    if not top_users:
        await message.answer("📭 Hozircha reyting bo'sh")
        return
    
    text = "🏆 <b>TOP 10 O'yinchilar</b>\n\n"
    
    medals = ["🥇", "🥈", "🥉"]
    for i, user in enumerate(top_users, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} <b>{user.full_name}</b> - {user.elo_score} ELO\n"
    
    await message.answer(text)


@router.message(F.text == "ℹ️ Yordam")
async def cmd_help(message: Message):
    """Show help."""
    await message.answer(
        "ℹ️ <b>Gaming Club Bot yordami</b>\n\n"
        "<b>🎮 Turnirlar:</b>\n"
        "• Aktiv va kelayotgan turnirlarni ko'ring\n"
        "• Ro'yxatdan o'ting va qatnashing\n"
        "• Bracket va natijalarni kuzating\n\n"
        "<b>👤 Profil:</b>\n"
        "• O'yin ID larini qo'shing\n"
        "• Statistikangizni ko'ring\n"
        "• ELO reytingingizni kuzating\n\n"
        "<b>🏆 Reyting:</b>\n"
        "• Top 10 o'yinchilarni ko'ring\n"
        "• O'z o'rningizni bilib oling\n\n"
        "Savollar bo'lsa admin bilan bog'laning!"
    )


@router.callback_query(F.data == "back:main")
async def back_to_main(callback: CallbackQuery):
    """Back to main menu."""
    user = storage.get_user(callback.from_user.id)
    is_admin = user and user.is_admin
    
    await callback.message.delete()
    await callback.message.answer(
        "🏠 <b>Asosiy menyu</b>",
        reply_markup=main_menu_kb(is_admin)
    )
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel_action(callback: CallbackQuery, state: FSMContext):
    """Cancel current action."""
    await state.clear()
    await callback.message.delete()
    await callback.answer("❌ Bekor qilindi")
