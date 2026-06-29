"""User FSM states."""
from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """States for user registration."""
    waiting_for_name = State()
    waiting_for_game_selection = State()
    waiting_for_game_id = State()


class ProfileStates(StatesGroup):
    """States for profile editing."""
    waiting_for_game_type = State()
    waiting_for_game_id = State()
    waiting_for_nickname = State()
