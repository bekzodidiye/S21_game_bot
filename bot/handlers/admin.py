"""Admin handlers."""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from datetime import datetime

from bot.keyboards.admin_kb import (
    admin_panel_kb, event_management_kb, event_format_kb,
    event_actions_kb, confirm_action_kb
)
from bot.keyboards.user_kb import game_types_kb
from bot.states.event_states import EventCreationStates
from bot.utils.storage import storage
from bot.utils.bracket import bracket_generator
from core.config import settings
from core.logger import logger

router = Router()


# Admin filter
def is_admin(user_id: int) -> bool:
    """Check if user is admin."""
    return user_id in settings.admin_ids_list


@router.message(F.text == "⚙️ Admin Panel")
@router.message(Command("admin"))
async def show_admin_panel(message: Message):
    """Show admin panel."""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return
    
    await message.answer(
        "⚙️ <b>Admin Panel</b>\n\n"
        "Bot boshqaruvi uchun quyidagi bo'limlardan birini tanlang:",
        reply_markup=admin_panel_kb()
    )


@router.callback_query(F.data == "admin:panel")
async def back_to_admin_panel(callback: CallbackQuery):
    """Back to admin panel."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    await callback.message.edit_text(
        "⚙️ <b>Admin Panel</b>\n\n"
        "Bot boshqaruvi uchun quyidagi bo'limlardan birini tanlang:",
        reply_markup=admin_panel_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "admin:events")
async def show_event_management(callback: CallbackQuery):
    """Show event management."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🎮 <b>Event boshqaruvi</b>\n\n"
        "Yangi turnir yarating yoki mavjudlarni boshqaring:",
        reply_markup=event_management_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "admin:event:create")
async def start_event_creation(callback: CallbackQuery, state: FSMContext):
    """Start event creation."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    await callback.message.edit_text(
        "➕ <b>Yangi turnir yaratish</b>\n\n"
        "📝 Turnir nomini kiriting:"
    )
    await state.set_state(EventCreationStates.waiting_for_title)
    await callback.answer()


@router.message(EventCreationStates.waiting_for_title)
async def get_event_title(message: Message, state: FSMContext):
    """Get event title."""
    title = message.text.strip()
    
    if len(title) < 3:
        await message.answer("❌ Nom juda qisqa. Kamida 3 ta belgi bo'lishi kerak:")
        return
    
    await state.update_data(title=title)
    await message.answer(
        f"✅ <b>Nom:</b> {title}\n\n"
        "🎮 O'yin turini tanlang:",
        reply_markup=game_types_kb()
    )
    await state.set_state(EventCreationStates.waiting_for_game_type)


@router.callback_query(EventCreationStates.waiting_for_game_type, F.data.startswith("game:"))
async def get_event_game_type(callback: CallbackQuery, state: FSMContext):
    """Get event game type."""
    game_type = callback.data.split(":")[1]
    await state.update_data(game_type=game_type)
    
    await callback.message.edit_text(
        "📊 Turnir formatini tanlang:",
        reply_markup=event_format_kb()
    )
    await state.set_state(EventCreationStates.waiting_for_format)
    await callback.answer()


@router.callback_query(EventCreationStates.waiting_for_format, F.data.startswith("format:"))
async def get_event_format(callback: CallbackQuery, state: FSMContext):
    """Get event format."""
    format_type = callback.data.split(":")[1]
    await state.update_data(format=format_type)
    
    await callback.message.edit_text(
        "👥 Maksimal ishtirokchilar sonini kiriting:\n\n"
        "Tavsiya: 8, 16, 32, 64"
    )
    await state.set_state(EventCreationStates.waiting_for_max_participants)
    await callback.answer()


@router.message(EventCreationStates.waiting_for_max_participants)
async def get_max_participants(message: Message, state: FSMContext):
    """Get max participants."""
    try:
        max_participants = int(message.text.strip())
        if max_participants < 2:
            await message.answer("❌ Kamida 2 ta ishtirokchi bo'lishi kerak:")
            return
        if max_participants > 128:
            await message.answer("❌ Maksimal 128 ta ishtirokchi:")
            return
    except ValueError:
        await message.answer("❌ Faqat raqam kiriting:")
        return
    
    await state.update_data(max_participants=max_participants)
    await message.answer(
        "💰 Sovrin haqida ma'lumot kiriting:\n\n"
        "Agar sovrin yo'q bo'lsa, 'yo'q' yoki '-' kiriting"
    )
    await state.set_state(EventCreationStates.waiting_for_prize)


@router.message(EventCreationStates.waiting_for_prize)
async def get_prize(message: Message, state: FSMContext):
    """Get prize info."""
    prize = message.text.strip()
    if prize.lower() in ['yo\'q', 'yoq', 'no', '-', 'none']:
        prize = None
    
    await state.update_data(prize=prize)
    await message.answer(
        "📅 Turnir boshlanish sanasi va vaqtini kiriting:\n\n"
        "Format: DD.MM.YYYY HH:MM\n"
        "Masalan: 30.06.2026 18:00\n\n"
        "Agar hozir boshlanishi kerak bo'lsa, 'hozir' yozing:"
    )
    await state.set_state(EventCreationStates.waiting_for_start_time)
    
@router.message(EventCreationStates.waiting_for_start_time)
async def get_start_time(message: Message, state: FSMContext):
    """Get event start time."""
    from datetime import datetime
    
    time_text = message.text.strip()
    
    if time_text.lower() in ['hozir', 'now']:
        start_time = datetime.now()
    else:
        try:
            start_time = datetime.strptime(time_text, "%d.%m.%Y %H:%M")
        except ValueError:
            await message.answer(
                "❌ Noto'g'ri format!\n\n"
                "Format: DD.MM.YYYY HH:MM\n"
                "Masalan: 30.06.2026 18:00"
            )
            return
    
    await state.update_data(start_time=start_time)
    
    # Show confirmation
    data = await state.get_data()
    
    game_names = {
        "pubg_mobile": "🎯 PUBG Mobile",
        "mlbb": "⚔️ Mobile Legends",
        "efootball": "⚽ eFootball",
        "free_fire": "🔫 Free Fire",
        "clash_royale": "🏰 Clash Royale",
        "other": "🎮 Boshqa"
    }
    
    format_names = {
        "single_elimination": "🏆 Single Elimination",
        "double_elimination": "🏆🏆 Double Elimination",
        "round_robin": "🔄 Round Robin",
        "group_stage": "📊 Group Stage",
        "swiss": "🔀 Swiss"
    }
    
    text = (
        "✅ <b>Turnir ma'lumotlari:</b>\n\n"
        f"📝 <b>Nom:</b> {data['title']}\n"
        f"🎮 <b>O'yin:</b> {game_names.get(data['game_type'], data['game_type'])}\n"
        f"📊 <b>Format:</b> {format_names.get(data['format'], data['format'])}\n"
        f"👥 <b>Ishtirokchilar:</b> {data['max_participants']}\n"
    )
    
    if data.get('prize'):
        text += f"💰 <b>Sovrin:</b> {data['prize']}\n"
    
    text += f"📅 <b>Boshlanish:</b> {start_time.strftime('%d.%m.%Y %H:%M')}\n"
    
    text += "\n❓ Turnir yaratilsinmi?"
    
    await message.answer(
        text,
        reply_markup=confirm_action_kb("create_event", "confirm")
    )
    await state.set_state(EventCreationStates.confirming)


@router.callback_query(EventCreationStates.confirming, F.data.startswith("confirm:create_event"))
async def confirm_event_creation(callback: CallbackQuery, state: FSMContext):
    """Confirm and create event."""
    data = await state.get_data()
    
    # Create event
    event = storage.create_event(
        title=data['title'],
        game_type=data['game_type'],
        format=data['format'],
        max_participants=data['max_participants'],
        prize=data.get('prize'),
        start_time=data.get('start_time'),
        created_by=callback.from_user.id
    )
    
    logger.info(f"Admin {callback.from_user.id} created event {event.id}: {event.title}")
    
    await callback.message.edit_text(
        f"✅ <b>Turnir yaratildi!</b>\n\n"
        f"🆔 ID: {event.id}\n"
        f"📝 Nom: {event.title}\n"
        f"📅 Boshlanish: {event.start_time.strftime('%d.%m.%Y %H:%M') if event.start_time else 'Belgilanmagan'}\n"
        f"📊 Holat: Ro'yxatdan o'tish ochiq\n\n"
        f"Foydalanuvchilar endi ro'yxatdan o'tishi mumkin!\n\n"
        f"Boshqarish: /manage_event_{event.id}",
        reply_markup=event_management_kb()
    )
    
    await state.clear()
    await callback.answer("✅ Turnir yaratildi!", show_alert=True)


@router.callback_query(F.data == "admin:matches")
async def show_all_matches(callback: CallbackQuery):
    """Show all matches."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    all_matches = list(storage.matches.values())
    
    if not all_matches:
        await callback.message.edit_text(
            "📭 <b>Matchlar yo'q</b>\n\n"
            "Hali birorta match yaratilmagan.",
            reply_markup=admin_panel_kb()
        )
        await callback.answer()
        return
    
    # Group by status
    by_status = {
        "scheduled": [],
        "in_progress": [],
        "completed": []
    }
    
    for match in all_matches:
        by_status[match.status].append(match)
    
    text = "🎮 <b>Barcha matchlar:</b>\n\n"
    
    for status, matches in by_status.items():
        if matches:
            status_names = {
                "scheduled": "⏳ Rejalashtirilgan",
                "in_progress": "🔵 Davom etmoqda",
                "completed": "✅ Yakunlangan"
            }
            text += f"<b>{status_names[status]} ({len(matches)}):</b>\n"
            for match in matches[:5]:  # Show first 5
                event = storage.get_event(match.event_id)
                text += f"  • Match #{match.id} - {event.title if event else 'Unknown'}\n"
            if len(matches) > 5:
                text += f"  ... va yana {len(matches) - 5} ta\n"
            text += "\n"
    
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()


@router.callback_query(F.data == "admin:users_list")
async def show_users(callback: CallbackQuery):
    """Show users list."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    users = list(storage.users.values())
    
    text = f"👥 <b>Foydalanuvchilar ({len(users)}):</b>\n\n"
    
    for user in users[:20]:  # Show first 20
        text += (
            f"• {user.full_name} (@{user.username or 'no_username'})\n"
            f"  ID: {user.telegram_id} | ELO: {user.elo_score}\n\n"
        )
    
    if len(users) > 20:
        text += f"\n... va yana {len(users) - 20} ta foydalanuvchi"
    
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()


@router.callback_query(F.data == "admin:channels_info")
async def show_channel_settings(callback: CallbackQuery):
    """Show channel settings."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    from core.config import settings
    
    text = (
        "📢 <b>Kanal sozlamalari</b>\n\n"
        f"📱 <b>E'lon kanali:</b>\n"
        f"Channel ID: {settings.announcement_channel_id}\n\n"
        f"<i>Majburiy obuna funksiyasi keyingi versiyada qo'shiladi.</i>\n\n"
        f"Hozircha .env fayldan sozlanadi:\n"
        f"<code>ANNOUNCEMENT_CHANNEL_ID=-1001234567890</code>"
    )
    
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()


@router.callback_query(F.data == "admin:broadcast_info")
async def show_broadcast(callback: CallbackQuery):
    """Show broadcast options."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    total_users = len(storage.users)
    
    text = (
        "📣 <b>E'lon yuborish</b>\n\n"
        f"👥 <b>Jami foydalanuvchilar:</b> {total_users}\n\n"
        f"<i>Broadcast funksiyasi keyingi versiyada qo'shiladi.</i>\n\n"
        f"Hozircha adminlar qo'lda xabar yuborishi mumkin."
    )
    
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()
    
    game_names = {
        "pubg_mobile": "🎯 PUBG Mobile",
        "mlbb": "⚔️ Mobile Legends",
        "efootball": "⚽ eFootball",
        "free_fire": "🔫 Free Fire",
        "clash_royale": "🏰 Clash Royale",
        "other": "🎮 Boshqa"
    }
    
    format_names = {
        "single_elimination": "🏆 Single Elimination",
        "double_elimination": "🏆🏆 Double Elimination",
        "round_robin": "🔄 Round Robin",
        "group_stage": "📊 Group Stage",
        "swiss": "🔀 Swiss"
    }
    
    text = (
        "✅ <b>Turnir ma'lumotlari:</b>\n\n"
        f"📝 <b>Nom:</b> {data['title']}\n"
        f"🎮 <b>O'yin:</b> {game_names.get(data['game_type'], data['game_type'])}\n"
        f"📊 <b>Format:</b> {format_names.get(data['format'], data['format'])}\n"
        f"👥 <b>Ishtirokchilar:</b> {data['max_participants']}\n"
    )
    
    if prize:
        text += f"💰 <b>Sovrin:</b> {prize}\n"
    
    text += "\n❓ Turniryaratilsinmi?"
    
    await message.answer(
        text,
        reply_markup=confirm_action_kb("create_event", "confirm")
    )
    await state.set_state(EventCreationStates.confirming)


@router.callback_query(EventCreationStates.confirming, F.data.startswith("confirm:create_event"))
async def confirm_event_creation(callback: CallbackQuery, state: FSMContext):
    """Confirm and create event."""
    data = await state.get_data()
    
    # Create event
    event = storage.create_event(
        title=data['title'],
        game_type=data['game_type'],
        format=data['format'],
        max_participants=data['max_participants'],
        prize=data.get('prize'),
        created_by=callback.from_user.id
    )
    
    logger.info(f"Admin {callback.from_user.id} created event {event.id}: {event.title}")
    
    await callback.message.edit_text(
        f"✅ <b>Turnir yaratildi!</b>\n\n"
        f"🆔 ID: {event.id}\n"
        f"📝 Nom: {event.title}\n"
        f"📊 Holat: Ro'yxatdan o'tish ochiq\n\n"
        f"Foydalanuvchilar endi ro'yxatdan o'tishi mumkin!\n\n"
        f"Boshqarish: /manage_event_{event.id}",
        reply_markup=event_management_kb()
    )
    
    await state.clear()
    await callback.answer("✅ Turnir yaratildi!", show_alert=True)


@router.callback_query(F.data == "admin:event:list")
async def list_events(callback: CallbackQuery):
    """List all events."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    events = storage.get_all_events()
    
    if not events:
        await callback.message.edit_text(
            "📭 <b>Hozircha eventlar yo'q</b>\n\n"
            "Yangi turnir yaratish uchun 'Yangi event' tugmasini bosing.",
            reply_markup=event_management_kb()
        )
        await callback.answer()
        return
    
    text = "📋 <b>Barcha turnirlar:</b>\n\n"
    
    status_emoji = {
        "registration": "🟢",
        "in_progress": "🔵",
        "completed": "⚫"
    }
    
    for event in events:
        emoji = status_emoji.get(event.status, "⚪")
        text += (
            f"{emoji} <b>{event.title}</b>\n"
            f"   👥 {len(event.participants)}/{event.max_participants} | "
            f"Status: {event.status}\n"
            f"   /manage_event_{event.id}\n\n"
        )
    
    await callback.message.edit_text(text, reply_markup=event_management_kb())
    await callback.answer()


@router.message(F.text.regexp(r'/manage_event_(\d+)'))
async def manage_event(message: Message):
    """Manage specific event."""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return
    
    try:
        event_id = int(message.text.split("_")[-1])
    except:
        await message.answer("❌ Noto'g'ri event ID")
        return
    
    event = storage.get_event(event_id)
    if not event:
        await message.answer("❌ Turnir topilmadi")
        return
    
    text = (
        f"🎮 <b>Turnir boshqaruvi</b>\n\n"
        f"🆔 ID: {event.id}\n"
        f"📝 Nom: {event.title}\n"
        f"🎮 O'yin: {event.game_type.replace('_', ' ').title()}\n"
        f"📊 Format: {event.format.replace('_', ' ').title()}\n"
        f"👥 Ishtirokchilar: {len(event.participants)}/{event.max_participants}\n"
        f"📊 Status: {event.status.upper()}\n"
    )
    
    if event.prize:
        text += f"💰 Sovrin: {event.prize}\n"
    
    await message.answer(
        text,
        reply_markup=event_actions_kb(event.id, event.status)
    )


@router.callback_query(F.data.startswith("admin:event:start:"))
async def start_tournament(callback: CallbackQuery):
    """Start tournament - send notifications and show random button."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    event_id = int(callback.data.split(":")[-1])
    event = storage.get_event(event_id)
    
    if not event:
        await callback.answer("❌ Turnir topilmadi", show_alert=True)
        return
    
    if len(event.participants) < 2:
        await callback.answer(
            "❌ Kamida 2 ta ishtirokchi kerak!",
            show_alert=True
        )
        return
    
    # Update status to ready
    event.status = "ready"
    
    logger.info(f"Admin {callback.from_user.id} preparing to start event {event_id}")
    
    # Send notification to all participants
    for participant_id in event.participants:
        try:
            user = storage.get_user(participant_id)
            await callback.message.bot.send_message(
                participant_id,
                f"🎮 <b>TURNIR BOSHLANDI!</b>\n\n"
                f"🏆 <b>{event.title}</b>\n"
                f"📊 Format: {event.format.replace('_', ' ').title()}\n"
                f"👥 Ishtirokchilar: {len(event.participants)}\n\n"
                f"Bracket tez orada tuziladi va sizga raqibingiz haqida xabar beriladi!\n\n"
                f"Omad! 🍀"
            )
            logger.info(f"Notified participant {participant_id} ({user.full_name if user else 'Unknown'})")
        except Exception as e:
            logger.error(f"Failed to notify participant {participant_id}: {e}")
    
    # Show random/bracket button to admin
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🎲 Random (Bracket tuzish)", callback_data=f"admin:event:generate_bracket:{event_id}")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"admin:event:list")
    )
    
    await callback.message.edit_text(
        f"✅ <b>Turnir boshlandi!</b>\n\n"
        f"📝 <b>Nom:</b> {event.title}\n"
        f"👥 <b>Ishtirokchilar:</b> {len(event.participants)}\n"
        f"📊 <b>Status:</b> Tayyor\n\n"
        f"Barcha ishtirokchilarga xabar yuborildi! ✉️\n\n"
        f"Endi <b>Random</b> tugmasini bosib bracket tuzishingiz mumkin:",
        reply_markup=builder.as_markup()
    )
    await callback.answer("✅ Barcha ishtirokchilarga xabar yuborildi!", show_alert=True)


@router.callback_query(F.data == "admin:stats")
async def show_stats(callback: CallbackQuery):
    """Show bot statistics."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    total_users = len(storage.users)
    total_events = len(storage.events)
    active_events = len(storage.get_active_events())
    
    text = (
        "📊 <b>Bot statistikasi</b>\n\n"
        f"👥 <b>Foydalanuvchilar:</b> {total_users}\n"
        f"🎮 <b>Jami turnirlar:</b> {total_events}\n"
        f"🟢 <b>Aktiv turnirlar:</b> {active_events}\n"
    )
    
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:event:participants:"))
async def show_participants(callback: CallbackQuery):
    """Show event participants."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    event_id = int(callback.data.split(":")[-1])
    event = storage.get_event(event_id)
    
    if not event:
        await callback.answer("❌ Event topilmadi", show_alert=True)
        return
    
    if not event.participants:
        await callback.message.edit_text(
            f"👥 <b>Ishtirokchilar ({event.title})</b>\n\n"
            f"❌ Hozircha ishtirokchilar yo'q",
            reply_markup=event_actions_kb(event_id, event.status)
        )
        await callback.answer()
        return
    
    text = f"👥 <b>Ishtirokchilar ({len(event.participants)}/{event.max_participants})</b>\n\n"
    
    for i, user_id in enumerate(event.participants, 1):
        user = storage.get_user(user_id)
        if user:
            text += f"{i}. {user.full_name} (@{user.username or 'no_username'}) - {user.elo_score} ELO\n"
    
    await callback.message.edit_text(
        text,
        reply_markup=event_actions_kb(event_id, event.status)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:event:generate_bracket:"))
async def generate_bracket_random(callback: CallbackQuery):
    """Generate bracket with random pairings."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    event_id = int(callback.data.split(":")[-1])
    event = storage.get_event(event_id)
    
    if not event:
        await callback.answer("❌ Event topilmadi", show_alert=True)
        return
    
    if len(event.participants) < 2:
        await callback.answer("❌ Kamida 2 ta ishtirokchi kerak!", show_alert=True)
        return
    
    # Generate bracket with random shuffle
    try:
        from bot.utils.bracket import bracket_generator
        
        if event.format == "single_elimination":
            matches = bracket_generator.generate_single_elimination(event.participants, shuffle=True)
        elif event.format == "round_robin":
            rounds = bracket_generator.generate_round_robin(event.participants)
            matches = []
            for round_num, round_matches in rounds.items():
                matches.extend(round_matches)
        else:
            matches = bracket_generator.generate_single_elimination(event.participants, shuffle=True)
        
        # Create matches in storage and store them
        created_matches = []
        for bracket_match in matches:
            match = storage.create_match(
                event_id=event_id,
                round_number=bracket_match.round_number,
                match_number=bracket_match.match_number,
                player1_id=bracket_match.player1_id,
                player2_id=bracket_match.player2_id
            )
            created_matches.append(match)
        
        # Update event status
        event.status = "in_progress"
        
        # Build admin bracket view
        round_1_matches = [m for m in created_matches if m.round_number == 1]
        
        admin_text = (
            f"🎲 <b>BRACKET TUZILDI!</b>\n\n"
            f"🏆 <b>{event.title}</b>\n"
            f"📊 Format: {event.format.replace('_', ' ').title()}\n"
            f"👥 Ishtirokchilar: {len(event.participants)}\n"
            f"🎯 1-Raund matchlar: {len(round_1_matches)}\n\n"
            f"<b>📋 1-RAUND JUFTLIKLAR:</b>\n\n"
        )
        
        for i, match in enumerate(round_1_matches, 1):
            player1 = storage.get_user(match.player1_id)
            player2 = storage.get_user(match.player2_id) if match.player2_id else None
            
            if player2:
                admin_text += (
                    f"<b>Match {match.id}:</b>\n"
                    f"  👤 {player1.full_name if player1 else 'Unknown'}\n"
                    f"       VS\n"
                    f"  👤 {player2.full_name}\n\n"
                )
            else:
                admin_text += f"<b>Match {match.id}:</b> {player1.full_name if player1 else 'Unknown'} (Bye)\n\n"
        
        # Send match info to each participant
        for match in round_1_matches:
            player1_id = match.player1_id
            player2_id = match.player2_id
            
            player1 = storage.get_user(player1_id)
            player2 = storage.get_user(player2_id) if player2_id else None
            
            if player2:
                # Notify player 1
                try:
                    await callback.message.bot.send_message(
                        player1_id,
                        f"🎮 <b>1-RAUND BOSHLANDI!</b>\n\n"
                        f"🏆 Turnir: {event.title}\n"
                        f"📊 Raund: 1\n\n"
                        f"👤 <b>Sizning raqibingiz:</b>\n"
                        f"  • {player2.full_name}\n"
                        f"  • @{player2.username or 'no_username'}\n"
                        f"  • ELO: {player2.elo_score}\n\n"
                        f"O'yin o'ynab, natijani yuboring:\n"
                        f"/submit_result_{match.id}\n\n"
                        f"Omad! 🍀"
                    )
                    logger.info(f"Notified player1 {player1_id} about match {match.id}")
                except Exception as e:
                    logger.error(f"Failed to notify player1 {player1_id}: {e}")
                
                # Notify player 2
                try:
                    await callback.message.bot.send_message(
                        player2_id,
                        f"🎮 <b>1-RAUND BOSHLANDI!</b>\n\n"
                        f"🏆 Turnir: {event.title}\n"
                        f"📊 Raund: 1\n\n"
                        f"👤 <b>Sizning raqibingiz:</b>\n"
                        f"  • {player1.full_name}\n"
                        f"  • @{player1.username or 'no_username'}\n"
                        f"  • ELO: {player1.elo_score}\n\n"
                        f"O'yin o'ynab, natijani yuboring:\n"
                        f"/submit_result_{match.id}\n\n"
                        f"Omad! 🍀"
                    )
                    logger.info(f"Notified player2 {player2_id} about match {match.id}")
                except Exception as e:
                    logger.error(f"Failed to notify player2 {player2_id}: {e}")
        
        logger.info(f"Admin {callback.from_user.id} generated bracket for event {event_id}")
        
        await callback.message.edit_text(
            admin_text + "\n✅ Barcha ishtirokchilarga xabar yuborildi!",
            reply_markup=event_actions_kb(event_id, "in_progress")
        )
        await callback.answer("✅ Bracket tuzildi va xabarlar yuborildi!", show_alert=True)
        
    except Exception as e:
        logger.error(f"Error generating bracket: {e}")
        await callback.answer(f"❌ Xatolik: {str(e)}", show_alert=True)


@router.callback_query(F.data.startswith("admin:event:bracket:"))
async def generate_bracket(callback: CallbackQuery):
    """Generate and show bracket."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    event_id = int(callback.data.split(":")[-1])
    event = storage.get_event(event_id)
    
    if not event:
        await callback.answer("❌ Event topilmadi", show_alert=True)
        return
    
    if len(event.participants) < 2:
        await callback.answer("❌ Kamida 2 ta ishtirokchi kerak!", show_alert=True)
        return
    
    # Generate bracket
    try:
        from bot.utils.bracket import bracket_generator
        
        if event.format == "single_elimination":
            matches = bracket_generator.generate_single_elimination(event.participants)
        elif event.format == "round_robin":
            rounds = bracket_generator.generate_round_robin(event.participants)
            matches = []
            for round_num, round_matches in rounds.items():
                matches.extend(round_matches)
        else:
            matches = bracket_generator.generate_single_elimination(event.participants)
        
        # Create matches in storage
        for bracket_match in matches:
            storage.create_match(
                event_id=event_id,
                round_number=bracket_match.round_number,
                match_number=bracket_match.match_number,
                player1_id=bracket_match.player1_id,
                player2_id=bracket_match.player2_id
            )
        
        # Update event status
        event.status = "in_progress"
        
        text = (
            f"✅ <b>Bracket yaratildi!</b>\n\n"
            f"📊 Format: {event.format.replace('_', ' ').title()}\n"
            f"👥 Ishtirokchilar: {len(event.participants)}\n"
            f"🎯 Matchlar soni: {len(matches)}\n"
            f"📈 Raund: {event.current_round}\n\n"
            f"Ishtirokchilarga xabar yuborildi!"
        )
        
        # Notify participants
        for participant_id in event.participants:
            try:
                user_matches = storage.get_user_matches(participant_id, event_id)
                if user_matches:
                    first_match = user_matches[0]
                    opponent_id = first_match.player2_id if first_match.player1_id == participant_id else first_match.player1_id
                    opponent = storage.get_user(opponent_id) if opponent_id else None
                    
                    await callback.message.bot.send_message(
                        participant_id,
                        f"🎮 <b>Turnir boshlandi!</b>\n\n"
                        f"🏆 {event.title}\n"
                        f"👤 Raqibingiz: {opponent.full_name if opponent else 'Bye'}\n"
                        f"📊 Raund: {first_match.round_number}\n\n"
                        f"Match: /match_{first_match.id}\n"
                        f"Natija yuborish: /submit_result_{first_match.id}"
                    )
            except Exception as e:
                logger.error(f"Failed to notify participant {participant_id}: {e}")
        
        await callback.message.edit_text(
            text,
            reply_markup=event_actions_kb(event_id, "in_progress")
        )
        await callback.answer("✅ Bracket yaratildi!", show_alert=True)
        
    except Exception as e:
        logger.error(f"Error generating bracket: {e}")
        await callback.answer(f"❌ Xatolik: {str(e)}", show_alert=True)


@router.callback_query(F.data.startswith("admin:event:view_bracket:"))
async def view_bracket(callback: CallbackQuery):
    """View tournament bracket with winner selection."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    event_id = int(callback.data.split(":")[-1])
    event = storage.get_event(event_id)
    
    if not event:
        await callback.answer("❌ Event topilmadi", show_alert=True)
        return
    
    matches = storage.get_event_matches(event_id)
    
    if not matches:
        await callback.answer("❌ Bracket hali yaratilmagan", show_alert=True)
        return
    
    # Group by round
    rounds = {}
    for match in matches:
        if match.round_number not in rounds:
            rounds[match.round_number] = []
        rounds[match.round_number].append(match)
    
    text = f"📊 <b>Bracket - {event.title}</b>\n\n"
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    
    for round_num in sorted(rounds.keys()):
        text += f"<b>📈 Raund {round_num}:</b>\n"
        for match in rounds[round_num]:
            player1 = storage.get_user(match.player1_id)
            player2 = storage.get_user(match.player2_id) if match.player2_id else None
            
            status_emoji = {
                "scheduled": "⏳",
                "in_progress": "🔵",
                "completed": "✅"
            }
            
            emoji = status_emoji.get(match.status, "⚪")
            
            if player2:
                text += f"{emoji} {player1.full_name if player1 else '?'} vs {player2.full_name}\n"
                
                # Add winner selection button for in-progress or scheduled matches
                if match.status in ["scheduled", "in_progress"]:
                    builder.row(
                        InlineKeyboardButton(
                            text=f"⚔️ Match {match.id}: Tanlash",
                            callback_data=f"admin:select_winner:{match.id}"
                        )
                    )
            else:
                text += f"{emoji} {player1.full_name if player1 else '?'} (Bye)\n"
            
            if match.status == "completed":
                winner = storage.get_user(match.winner_id) if match.winner_id else None
                text += f"   🏆 G'olib: {winner.full_name if winner else '?'}\n"
                text += f"   📊 Natija: {match.player1_score}-{match.player2_score}\n"
        text += "\n"
    
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"admin:events")
    )
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:select_winner:"))
async def select_winner_menu(callback: CallbackQuery):
    """Show winner selection menu."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    match_id = int(callback.data.split(":")[-1])
    match = storage.get_match(match_id)
    
    if not match:
        await callback.answer("❌ Match topilmadi", show_alert=True)
        return
    
    player1 = storage.get_user(match.player1_id)
    player2 = storage.get_user(match.player2_id) if match.player2_id else None
    event = storage.get_event(match.event_id)
    
    if not player2:
        await callback.answer("❌ Bu bye match, g'olib avtomatik", show_alert=True)
        return
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(
            text=f"🏆 {player1.full_name if player1 else 'Player 1'} yutdi",
            callback_data=f"admin:set_winner:{match_id}:{match.player1_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"🏆 {player2.full_name} yutdi",
            callback_data=f"admin:set_winner:{match_id}:{match.player2_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"admin:event:view_bracket:{match.event_id}")
    )
    
    text = (
        f"⚔️ <b>Match #{match_id}</b>\n\n"
        f"🏆 Turnir: {event.title if event else 'Unknown'}\n"
        f"📊 Raund: {match.round_number}\n\n"
        f"👤 <b>Player 1:</b> {player1.full_name if player1 else 'Unknown'}\n"
        f"👤 <b>Player 2:</b> {player2.full_name}\n\n"
        f"Kim yutdi?"
    )
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:set_winner:"))
async def set_winner(callback: CallbackQuery):
    """Set match winner manually by admin."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    parts = callback.data.split(":")
    match_id = int(parts[2])
    winner_id = int(parts[3])
    
    match = storage.get_match(match_id)
    if not match:
        await callback.answer("❌ Match topilmadi", show_alert=True)
        return
    
    # Set winner
    if storage.submit_match_result(match_id, winner_id, 1, 0):  # Dummy scores
        winner = storage.get_user(winner_id)
        loser_id = match.player1_id if winner_id == match.player2_id else match.player2_id
        loser = storage.get_user(loser_id)
        
        logger.info(f"Admin {callback.from_user.id} set winner for match {match_id}: {winner_id}")
        
        # Notify both players
        try:
            await callback.message.bot.send_message(
                winner_id,
                f"🏆 <b>SIZ YUTDINGIZ!</b>\n\n"
                f"Match #{match_id} - Raund {match.round_number}\n"
                f"Raqib: {loser.full_name if loser else 'Unknown'}\n\n"
                f"Tabriklaymiz! Keyingi raund uchun kuting."
            )
        except:
            pass
        
        try:
            await callback.message.bot.send_message(
                loser_id,
                f"❌ <b>Mag'lubiyat</b>\n\n"
                f"Match #{match_id} - Raund {match.round_number}\n"
                f"G'olib: {winner.full_name if winner else 'Unknown'}\n\n"
                f"Rahmat ishtirok qilganingiz uchun!"
            )
        except:
            pass
        
        await callback.answer(f"✅ {winner.full_name if winner else 'Player'} g'olib deb belgilandi!", show_alert=True)
        
        # Return to bracket view
        event_id = match.event_id
        await callback.message.edit_text(
            f"✅ <b>G'olib belgilandi!</b>\n\n"
            f"🏆 {winner.full_name if winner else 'Unknown'}\n\n"
            f"Bracket ko'rish: /manage_event_{event_id}",
            reply_markup=event_actions_kb(event_id, storage.get_event(event_id).status if storage.get_event(event_id) else "in_progress")
        )
    else:
        await callback.answer("❌ Xatolik yuz berdi", show_alert=True)


@router.callback_query(F.data == "admin:disputes")
async def show_disputes(callback: CallbackQuery):
    """Show open disputes."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    disputes = storage.get_open_disputes()
    
    if not disputes:
        await callback.message.edit_text(
            "✅ <b>E'tirozlar yo'q</b>\n\n"
            "Hammasi tartibda!",
            reply_markup=admin_panel_kb()
        )
        await callback.answer()
        return
    
    text = f"⚠️ <b>Ochiq e'tirozlar ({len(disputes)}):</b>\n\n"
    
    for dispute in disputes:
        match = storage.get_match(dispute.match_id)
        user = storage.get_user(dispute.reporter_id)
        
        text += (
            f"🆔 Dispute #{dispute.id}\n"
            f"🎮 Match: #{dispute.match_id}\n"
            f"👤 User: {user.full_name if user else 'Unknown'}\n"
            f"📝 Sabab: {dispute.reason[:50]}...\n"
            f"/view_dispute_{dispute.id}\n\n"
        )
    
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()


@router.message(F.text.startswith("/view_dispute_"))
async def view_dispute(message: Message):
    """View dispute details."""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return
    
    try:
        dispute_id = int(message.text.split("_")[-1])
    except:
        await message.answer("❌ Noto'g'ri dispute ID")
        return
    
    dispute = storage.get_dispute(dispute_id)
    if not dispute:
        await message.answer("❌ Dispute topilmadi")
        return
    
    match = storage.get_match(dispute.match_id)
    user = storage.get_user(dispute.reporter_id)
    
    text = (
        f"⚠️ <b>E'tiroz #{dispute.id}</b>\n\n"
        f"🎮 <b>Match:</b> #{dispute.match_id}\n"
        f"👤 <b>Reporter:</b> {user.full_name if user else 'Unknown'}\n"
        f"📝 <b>Sabab:</b>\n{dispute.reason}\n\n"
        f"📊 <b>Status:</b> {dispute.status}\n"
    )
    
    if match:
        text += (
            f"\n📋 <b>Match ma'lumotlari:</b>\n"
            f"Natija: {match.player1_score}-{match.player2_score}\n"
            f"Status: {match.status}\n"
        )
        
        # Show screenshots
        if match.screenshots:
            text += f"📸 Screenshotlar: {len(match.screenshots)} ta\n"
    
    text += (
        f"\n<b>Adminlar:</b>\n"
        f"Hal qilish: /resolve_dispute_{dispute_id}_accept\n"
        f"Rad etish: /resolve_dispute_{dispute_id}_reject"
    )
    
    await message.answer(text)


@router.message(F.text.startswith("/resolve_dispute_"))
async def resolve_dispute(message: Message):
    """Resolve dispute."""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return
    
    try:
        parts = message.text.split("_")
        dispute_id = int(parts[2])
        action = parts[3]
    except:
        await message.answer("❌ Noto'g'ri format")
        return
    
    dispute = storage.get_dispute(dispute_id)
    if not dispute:
        await message.answer("❌ Dispute topilmadi")
        return
    
    resolution = "accepted" if action == "accept" else "rejected"
    
    if storage.resolve_dispute(dispute_id, resolution):
        await message.answer(
            f"✅ <b>E'tiroz hal qilindi!</b>\n\n"
            f"🆔 Dispute: #{dispute_id}\n"
            f"📊 Qaror: {resolution}\n\n"
            f"Foydalanuvchiga xabar yuborildi."
        )
        
        # Notify user
        try:
            await message.bot.send_message(
                dispute.reporter_id,
                f"⚠️ <b>E'tiroz hal qilindi</b>\n\n"
                f"🆔 Dispute: #{dispute_id}\n"
                f"📊 Qaror: {resolution}\n"
                f"👤 Admin: {message.from_user.full_name}"
            )
        except:
            pass
    else:
        await message.answer("❌ Xatolik yuz berdi")


@router.callback_query(F.data.startswith("admin:event:next_round:"))
async def next_round(callback: CallbackQuery):
    """Generate next round matches."""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q", show_alert=True)
        return
    
    event_id = int(callback.data.split(":")[-1])
    event = storage.get_event(event_id)
    
    if not event:
        await callback.answer("❌ Event topilmadi", show_alert=True)
        return
    
    # Get current round matches
    current_matches = storage.get_event_matches(event_id, event.current_round)
    
    # Check all completed
    incomplete = [m for m in current_matches if m.status != "completed"]
    if incomplete:
        await callback.answer(
            f"❌ {len(incomplete)} ta match hali tugamagan!",
            show_alert=True
        )
        return
    
    # Get winners
    winners = [(m.match_number, m.winner_id) for m in current_matches if m.winner_id]
    
    if len(winners) <= 1:
        await callback.answer("🏆 Turnir tugadi! Final g'olib aniqlandi!", show_alert=True)
        event.status = "completed"
        
        # Announce the champion
        if winners:
            champion = storage.get_user(winners[0][1])
            winner_message = (
                f"🏆🏆🏆 <b>CHEMPION!</b> 🏆🏆🏆\n\n"
                f"Tabriklaymiz, {champion.full_name if champion else 'Unknown'}!\n\n"
                f"🎮 Turnir: {event.title}\n"
                f"👑 Siz turnir g'olibi bo'ldingiz!\n\n"
            )
            if event.prize:
                winner_message += f"💰 Sovrin: {event.prize}\n\n"
            winner_message += "🎉 Ajoyib o'yin! 🎉"
            
            try:
                await callback.message.bot.send_message(winners[0][1], winner_message)
            except Exception as e:
                logger.error(f"Failed to notify champion: {e}")
        
        await callback.message.edit_text(
            f"🏆 <b>Turnir yakunlandi!</b>\n\n"
            f"G'olib: {storage.get_user(winners[0][1]).full_name if winners else 'Unknown'}\n\n"
            f"Tabriklaymiz! 🎉",
            reply_markup=event_actions_kb(event_id, "completed")
        )
        return
    
    # Generate next round
    from bot.utils.bracket import bracket_generator
    next_round_matches = bracket_generator.generate_next_round(winners, event.current_round + 1)
    
    # Create matches and store them
    created_matches = []
    for bracket_match in next_round_matches:
        match = storage.create_match(
            event_id=event_id,
            round_number=bracket_match.round_number,
            match_number=bracket_match.match_number,
            player1_id=bracket_match.player1_id,
            player2_id=bracket_match.player2_id
        )
        created_matches.append(match)
    
    event.current_round += 1
    
    # Send notifications to all participants in the new round
    for match in created_matches:
        player1 = storage.get_user(match.player1_id)
        player2 = storage.get_user(match.player2_id) if match.player2_id else None
        
        if player2:
            # Notify player 1
            try:
                await callback.message.bot.send_message(
                    match.player1_id,
                    f"🎮 <b>{event.current_round}-RAUND BOSHLANDI!</b>\n\n"
                    f"🏆 Turnir: {event.title}\n"
                    f"📊 Raund: {event.current_round}\n\n"
                    f"👤 <b>Sizning raqibingiz:</b>\n"
                    f"  • {player2.full_name}\n"
                    f"  • @{player2.username or 'no_username'}\n"
                    f"  • ELO: {player2.elo_score}\n\n"
                    f"O'yin o'ynab, natijani yuboring:\n"
                    f"/submit_result_{match.id}\n\n"
                    f"Omad! 🍀"
                )
                logger.info(f"Notified player1 {match.player1_id} for round {event.current_round} match {match.id}")
            except Exception as e:
                logger.error(f"Failed to notify player1 {match.player1_id}: {e}")
            
            # Notify player 2
            try:
                await callback.message.bot.send_message(
                    match.player2_id,
                    f"🎮 <b>{event.current_round}-RAUND BOSHLANDI!</b>\n\n"
                    f"🏆 Turnir: {event.title}\n"
                    f"📊 Raund: {event.current_round}\n\n"
                    f"👤 <b>Sizning raqibingiz:</b>\n"
                    f"  • {player1.full_name}\n"
                    f"  • @{player1.username or 'no_username'}\n"
                    f"  • ELO: {player1.elo_score}\n\n"
                    f"O'yin o'ynab, natijani yuboring:\n"
                    f"/submit_result_{match.id}\n\n"
                    f"Omad! 🍀"
                )
                logger.info(f"Notified player2 {match.player2_id} for round {event.current_round} match {match.id}")
            except Exception as e:
                logger.error(f"Failed to notify player2 {match.player2_id}: {e}")
    
    await callback.message.edit_text(
        f"✅ <b>Keyingi raund yaratildi!</b>\n\n"
        f"📈 Raund: {event.current_round}\n"
        f"🎯 Matchlar: {len(next_round_matches)}\n\n"
        f"Barcha ishtirokchilarga xabar yuborildi! ✉️",
        reply_markup=event_actions_kb(event_id, event.status)
    )
    await callback.answer("✅ Keyingi raund boshlandi va xabarlar yuborildi!", show_alert=True)
