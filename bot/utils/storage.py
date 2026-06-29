"""In-memory storage for bot data (when DB is not available)."""
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class User:
    """User data."""
    telegram_id: int
    username: Optional[str]
    full_name: str
    elo_score: int = 1000
    is_admin: bool = False
    game_profiles: Dict[str, str] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Event:
    """Event data."""
    id: int
    title: str
    game_type: str
    format: str
    max_participants: int
    participants: List[int] = field(default_factory=list)
    status: str = "registration"
    prize: Optional[str] = None
    start_time: Optional[datetime] = None
    created_by: int = 0
    current_round: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    first_place_id: Optional[int] = None
    second_place_id: Optional[int] = None
    third_place_id: Optional[int] = None


@dataclass
class Match:
    """Match data."""
    id: int
    event_id: int
    round_number: int
    match_number: int
    player1_id: int
    player2_id: Optional[int]
    winner_id: Optional[int] = None
    player1_score: Optional[int] = None
    player2_score: Optional[int] = None
    status: str = "scheduled"  # scheduled, in_progress, completed
    screenshots: List[str] = field(default_factory=list)  # file_ids


@dataclass
class Dispute:
    """Dispute data."""
    id: int
    match_id: int
    reporter_id: int
    reason: str
    status: str = "open"  # open, resolved
    resolution: Optional[str] = None


class InMemoryStorage:
    """Simple in-memory storage."""
    
    def __init__(self):
        self.users: Dict[int, User] = {}
        self.events: Dict[int, Event] = {}
        self.matches: Dict[int, Match] = {}
        self.disputes: Dict[int, Dispute] = {}
        self.next_event_id = 1
        self.next_match_id = 1
        self.next_dispute_id = 1
    
    # User methods
    def get_user(self, telegram_id: int) -> Optional[User]:
        """Get user by telegram ID."""
        return self.users.get(telegram_id)
    
    def create_user(self, telegram_id: int, username: Optional[str], full_name: str, is_admin: bool = False) -> User:
        """Create new user."""
        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            is_admin=is_admin
        )
        self.users[telegram_id] = user
        return user
    
    def get_or_create_user(self, telegram_id: int, username: Optional[str], full_name: str, is_admin: bool = False) -> User:
        """Get or create user."""
        user = self.get_user(telegram_id)
        if not user:
            user = self.create_user(telegram_id, username, full_name, is_admin)
        return user
    
    def add_game_profile(self, telegram_id: int, game_type: str, game_id: str):
        """Add game profile to user."""
        user = self.get_user(telegram_id)
        if user:
            user.game_profiles[game_type] = game_id
    
    # Event methods
    def create_event(
        self,
        title: str,
        game_type: str,
        format: str,
        max_participants: int,
        created_by: int,
        prize: Optional[str] = None,
        start_time: Optional[datetime] = None
    ) -> Event:
        """Create new event."""
        event = Event(
            id=self.next_event_id,
            title=title,
            game_type=game_type,
            format=format,
            max_participants=max_participants,
            prize=prize,
            start_time=start_time,
            created_by=created_by
        )
        self.events[self.next_event_id] = event
        self.next_event_id += 1
        return event
    
    def get_event(self, event_id: int) -> Optional[Event]:
        """Get event by ID."""
        return self.events.get(event_id)
    
    def get_active_events(self) -> List[Event]:
        """Get all active events."""
        return [e for e in self.events.values() if e.status == "registration"]
    
    def get_all_events(self) -> List[Event]:
        """Get all events."""
        return list(self.events.values())
    
    def register_participant(self, event_id: int, user_id: int) -> bool:
        """Register user for event."""
        event = self.get_event(event_id)
        if event and user_id not in event.participants and len(event.participants) < event.max_participants:
            event.participants.append(user_id)
            return True
        return False
    
    def start_event(self, event_id: int) -> bool:
        """Start event (close registration)."""
        event = self.get_event(event_id)
        if event:
            event.status = "in_progress"
            return True
        return False
    
    def get_leaderboard(self, limit: int = 10) -> List[User]:
        """Get top users by ELO."""
        users = sorted(self.users.values(), key=lambda u: u.elo_score, reverse=True)
        return users[:limit]
    
    # Match methods
    def create_match(
        self,
        event_id: int,
        round_number: int,
        match_number: int,
        player1_id: int,
        player2_id: Optional[int]
    ) -> Match:
        """Create new match."""
        match = Match(
            id=self.next_match_id,
            event_id=event_id,
            round_number=round_number,
            match_number=match_number,
            player1_id=player1_id,
            player2_id=player2_id
        )
        self.matches[self.next_match_id] = match
        self.next_match_id += 1
        return match
    
    def get_match(self, match_id: int) -> Optional[Match]:
        """Get match by ID."""
        return self.matches.get(match_id)
    
    def get_event_matches(self, event_id: int, round_number: Optional[int] = None) -> List[Match]:
        """Get matches for event."""
        matches = [m for m in self.matches.values() if m.event_id == event_id]
        if round_number:
            matches = [m for m in matches if m.round_number == round_number]
        return matches
    
    def get_user_matches(self, user_id: int, event_id: Optional[int] = None) -> List[Match]:
        """Get matches for user."""
        matches = [
            m for m in self.matches.values()
            if m.player1_id == user_id or m.player2_id == user_id
        ]
        if event_id:
            matches = [m for m in matches if m.event_id == event_id]
        return matches
    
    def submit_match_result(
        self,
        match_id: int,
        winner_id: int,
        player1_score: int,
        player2_score: int
    ) -> bool:
        """Submit match result."""
        match = self.get_match(match_id)
        if match:
            match.winner_id = winner_id
            match.player1_score = player1_score
            match.player2_score = player2_score
            match.status = "completed"
            
            # Update ELO
            winner = self.get_user(winner_id)
            loser_id = match.player1_id if winner_id == match.player2_id else match.player2_id
            loser = self.get_user(loser_id) if loser_id else None
            
            if winner and loser:
                # Simple ELO update
                winner.elo_score += 25
                loser.elo_score = max(0, loser.elo_score - 15)
            
            return True
        return False
    
    def add_screenshot(self, match_id: int, file_id: str) -> bool:
        """Add screenshot to match."""
        match = self.get_match(match_id)
        if match:
            match.screenshots.append(file_id)
            return True
        return False
    
    # Dispute methods
    def create_dispute(self, match_id: int, reporter_id: int, reason: str) -> Dispute:
        """Create dispute."""
        dispute = Dispute(
            id=self.next_dispute_id,
            match_id=match_id,
            reporter_id=reporter_id,
            reason=reason
        )
        self.disputes[self.next_dispute_id] = dispute
        self.next_dispute_id += 1
        return dispute
    
    def get_dispute(self, dispute_id: int) -> Optional[Dispute]:
        """Get dispute by ID."""
        return self.disputes.get(dispute_id)
    
    def get_open_disputes(self) -> List[Dispute]:
        """Get all open disputes."""
        return [d for d in self.disputes.values() if d.status == "open"]
    
    def resolve_dispute(self, dispute_id: int, resolution: str) -> bool:
        """Resolve dispute."""
        dispute = self.get_dispute(dispute_id)
        if dispute:
            dispute.status = "resolved"
            dispute.resolution = resolution
            return True
        return False


# Global storage instance
storage = InMemoryStorage()
