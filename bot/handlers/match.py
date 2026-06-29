"""Match handlers."""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.user_kb import cancel_kb
from bot.states.match_states import MatchResultStates, DisputeStates
from bot.utils.storage import storage
from core.logger import logger

router = Router()


@router.message(F.text.startswith("/match_"))
async def show_match(message: Message):
    """Show match details."""
    try:
        match_id = int(message.text.split("_")[1])
    except:
        await message.answer("❌ Noto'g'ri match ID")
        return
    
    match = storage.get_match(match_id)
    if not match:
        await message.answer("❌ Match topilmadi")
        return
    
    user_id = message.from_user.id
    
    # Check if user is participant
    if user_id not in [match.player1_id, match.player2_id]:
        await message.answer("❌ Siz bu matchda ishtirok etmaysiz")
        return
    
    event = storage.get_event(match.event_id)
    player1 = storage.get_user(match.player1_id)
    player2 = storage.get_user(match.player2_id) if match.player2_id else None
    
    text = (
        f"🎮 <b>Match #{match.match_number}</b>\n\n"
        f"🏆 Turnir: {event.title if event else 'Unknown'}\n"
        f"📊 Raund: {match.round_number}\n\n"
    )
    
    if player2:
        text += (
            f"👤 <b>O'yinchi 1:</b> {player1.full_name if player1 else 'Unknown'}\n"
            f"👤 <b>O'yinchi 2:</b> {player2.full_name}\n\n"
        )
    else:
        text += f"👤 <b>O'yinchi:</b> {player1.full_name if player1 else 'Unknown'}\n"
        text += "⚠️ <i>Raqib yo'q (Bye)</i>\n\n"
    
    if match.status == "completed":
        winner = storage.get_user(match.winner_id) if match.winner_id else None
        text += (
            f"✅ <b>Holat:</b> Yakunlandi\n"
            f"🏆 <b>G'olib:</b> {winner.full_name if winner else 'Unknown'}\n"
            f"📊 <b>Natija:</b> {match.player1_score} - {match.player2_score}\n"
        )
    elif match.status == "in_progress":
        text += (
            f"🔵 <b>Holat:</b> Davom etmoqda\n\n"
            f"Natijani yuboring: /submit_result_{match_id}"
        )
    else:
        text += (
            f"⏳ <b>Holat:</b> Rejalashtirilgan\n\n"
            f"Match boshlanishi kutilmoqda..."
        )
    
    await message.answer(text)


@router.message(F.text.startswith("/submit_result_"))
async def submit_result_start(message: Message, state: FSMContext):
    """Start result submission."""
    try:
        match_id = int(message.text.split("_")[2])
    except:
        await message.answer("❌ Noto'g'ri match ID")
        return
    
    match = storage.get_match(match_id)
    if not match:
        await message.answer("❌ Match topilmadi")
        return
    
    user_id = message.from_user.id
    
    # Check if user is participant
    if user_id not in [match.player1_id, match.player2_id]:
        await message.answer("❌ Siz bu matchda ishtirok etmaysiz")
        return
    
    if match.status == "completed":
        await message.answer("❌ Match allaqachon yakunlangan")
        return
    
    player1 = storage.get_user(match.player1_id)
    player2 = storage.get_user(match.player2_id) if match.player2_id else None
    
    await state.update_data(match_id=match_id)
    await message.answer(
        f"📊 <b>Natija kiritish</b>\n\n"
        f"👤 {player1.full_name if player1 else 'Unknown'}\n"
        f"👤 {player2.full_name if player2 else 'Unknown'}\n\n"
        f"Natijani kiriting (format: score1-score2):\n"
        f"Masalan: 2-1 yoki 16-14",
        reply_markup=cancel_kb()
    )
    await state.set_state(MatchResultStates.waiting_for_score)


@router.message(MatchResultStates.waiting_for_score)
async def get_match_score(message: Message, state: FSMContext):
    """Get match score."""
    score_text = message.text.strip()
    
    # Parse score
    try:
        if '-' in score_text:
            scores = score_text.split('-')
            score1 = int(scores[0].strip())
            score2 = int(scores[1].strip())
        else:
            await message.answer("❌ Noto'g'ri format. Masalan: 2-1")
            return
    except:
        await message.answer("❌ Noto'g'ri format. Masalan: 2-1")
        return
    
    data = await state.get_data()
    match_id = data.get('match_id')
    match = storage.get_match(match_id)
    
    if not match:
        await message.answer("❌ Match topilmadi")
        await state.clear()
        return
    
    # Determine winner
    if score1 > score2:
        winner_id = match.player1_id
    elif score2 > score1:
        winner_id = match.player2_id
    else:
        await message.answer("❌ Durang bo'lishi mumkin emas. G'olib bo'lishi kerak!")
        return
    
    await state.update_data(
        score1=score1,
        score2=score2,
        winner_id=winner_id
    )
    
    winner_text = "O'yinchi 1" if winner_id == match.player1_id else "O'yinchi 2"
    
    await message.answer(
        f"📊 <b>Natija tasdiqi</b>\n\n"
        f"Natija: {score1} - {score2}\n"
        f"G'olib: {winner_text}\n\n"
        f"📸 Endi screenshot yuklang (natijani tasdiqlovchi):",
        reply_markup=cancel_kb()
    )
    await state.set_state(MatchResultStates.waiting_for_screenshot)


@router.message(MatchResultStates.waiting_for_screenshot, F.photo)
async def get_match_screenshot(message: Message, state: FSMContext):
    """Get match screenshot."""
    photo = message.photo[-1]  # Biggest photo
    file_id = photo.file_id
    
    data = await state.get_data()
    match_id = data.get('match_id')
    score1 = data.get('score1')
    score2 = data.get('score2')
    winner_id = data.get('winner_id')
    
    # Save screenshot
    storage.add_screenshot(match_id, file_id)
    
    # Submit result
    if storage.submit_match_result(match_id, winner_id, score1, score2):
        match = storage.get_match(match_id)
        winner = storage.get_user(winner_id)
        
        await message.answer(
            f"✅ <b>Natija qabul qilindi!</b>\n\n"
            f"📊 Natija: {score1} - {score2}\n"
            f"🏆 G'olib: {winner.full_name if winner else 'Unknown'}\n"
            f"⭐ ELO yangilandi!\n\n"
            f"Raqibingiz ham tasdiqlagach natija rasmiy bo'ladi."
        )
        
        logger.info(f"Match {match_id} result submitted: {score1}-{score2}, winner: {winner_id}")
        
        # Notify opponent
        opponent_id = match.player1_id if winner_id == match.player2_id else match.player2_id
        if opponent_id:
            try:
                opponent = storage.get_user(opponent_id)
                await message.bot.send_message(
                    opponent_id,
                    f"📊 <b>Match natijasi</b>\n\n"
                    f"Raqibingiz natija yubordi:\n"
                    f"Natija: {score1} - {score2}\n\n"
                    f"Agar rozi bo'lmasangiz, e'tiroz bildiring:\n"
                    f"/dispute_{match_id}"
                )
            except:
                pass
    else:
        await message.answer("❌ Natijani saqlashda xatolik")
    
    await state.clear()


@router.message(MatchResultStates.waiting_for_screenshot, ~F.photo)
async def no_screenshot(message: Message):
    """No screenshot provided."""
    await message.answer(
        "❌ Iltimos, screenshot (rasm) yuboring!\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(F.text.startswith("/dispute_"))
async def start_dispute(message: Message, state: FSMContext):
    """Start dispute."""
    try:
        match_id = int(message.text.split("_")[1])
    except:
        await message.answer("❌ Noto'g'ri match ID")
        return
    
    match = storage.get_match(match_id)
    if not match:
        await message.answer("❌ Match topilmadi")
        return
    
    user_id = message.from_user.id
    
    # Check if user is participant
    if user_id not in [match.player1_id, match.player2_id]:
        await message.answer("❌ Siz bu matchda ishtirok etmaysiz")
        return
    
    await state.update_data(match_id=match_id)
    await message.answer(
        "⚠️ <b>E'tiroz bildirish</b>\n\n"
        "E'tiroz sababini yozing (batafsil):",
        reply_markup=cancel_kb()
    )
    await state.set_state(DisputeStates.waiting_for_reason)


@router.message(DisputeStates.waiting_for_reason)
async def get_dispute_reason(message: Message, state: FSMContext):
    """Get dispute reason."""
    reason = message.text.strip()
    
    if len(reason) < 10:
        await message.answer("❌ Sabab juda qisqa. Batafsil yozing (kamida 10 ta belgi):")
        return
    
    data = await state.get_data()
    match_id = data.get('match_id')
    
    # Create dispute
    dispute = storage.create_dispute(match_id, message.from_user.id, reason)
    
    await message.answer(
        f"✅ <b>E'tiroz yuborildi!</b>\n\n"
        f"🆔 E'tiroz ID: {dispute.id}\n"
        f"📝 Sabab: {reason}\n\n"
        f"Admin tez orada ko'rib chiqadi va sizga javob beradi."
    )
    
    logger.info(f"Dispute {dispute.id} created for match {match_id} by user {message.from_user.id}")
    
    # Notify admins
    from core.config import settings
    for admin_id in settings.admin_ids_list:
        try:
            await message.bot.send_message(
                admin_id,
                f"⚠️ <b>Yangi e'tiroz!</b>\n\n"
                f"🆔 Dispute ID: {dispute.id}\n"
                f"🎮 Match ID: {match_id}\n"
                f"👤 User: {message.from_user.full_name}\n"
                f"📝 Sabab: {reason}\n\n"
                f"Ko'rish: /view_dispute_{dispute.id}"
            )
        except:
            pass
    
    await state.clear()
