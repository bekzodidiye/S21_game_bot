"""Match result FSM states."""
from aiogram.fsm.state import State, StatesGroup


class MatchResultStates(StatesGroup):
    """States for submitting match results."""
    waiting_for_score = State()
    waiting_for_screenshot = State()
    confirming = State()


class DisputeStates(StatesGroup):
    """States for filing a dispute."""
    waiting_for_reason = State()
    waiting_for_evidence = State()
