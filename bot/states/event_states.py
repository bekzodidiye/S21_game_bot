"""Event creation FSM states."""
from aiogram.fsm.state import State, StatesGroup


class EventCreationStates(StatesGroup):
    """States for event creation."""
    waiting_for_title = State()
    waiting_for_game_type = State()
    waiting_for_format = State()
    waiting_for_max_participants = State()
    waiting_for_prize = State()
    waiting_for_start_time = State()
    waiting_for_rules = State()
    confirming = State()
