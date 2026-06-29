"""ELO rating calculation system."""
import math
from typing import Tuple
from core.config import settings


class EloCalculator:
    """Calculate ELO rating changes based on match results."""
    
    def __init__(self, k_factor: int = None):
        """
        Initialize ELO calculator.
        
        Args:
            k_factor: K-factor for ELO calculation (default from settings)
        """
        self.k_factor = k_factor or settings.elo_k_factor
    
    def expected_score(self, rating_a: int, rating_b: int) -> float:
        """
        Calculate expected score for player A against player B.
        
        Args:
            rating_a: Player A's current rating
            rating_b: Player B's current rating
            
        Returns:
            Expected score (0-1) for player A
        """
        return 1 / (1 + math.pow(10, (rating_b - rating_a) / 400))
    
    def calculate_new_rating(
        self,
        current_rating: int,
        opponent_rating: int,
        won: bool
    ) -> Tuple[int, int]:
        """
        Calculate new rating after a match.
        
        Args:
            current_rating: Player's current rating
            opponent_rating: Opponent's rating
            won: Whether player won (True) or lost (False)
            
        Returns:
            Tuple of (new_rating, rating_delta)
        """
        expected = self.expected_score(current_rating, opponent_rating)
        actual = 1.0 if won else 0.0
        
        delta = round(self.k_factor * (actual - expected))
        new_rating = max(0, current_rating + delta)  # ELO can't be negative
        
        return new_rating, delta
    
    def calculate_match_changes(
        self,
        winner_rating: int,
        loser_rating: int
    ) -> Tuple[int, int, int, int]:
        """
        Calculate rating changes for both players in a match.
        
        Args:
            winner_rating: Winner's current rating
            loser_rating: Loser's current rating
            
        Returns:
            Tuple of (winner_new_rating, winner_delta, loser_new_rating, loser_delta)
        """
        winner_new, winner_delta = self.calculate_new_rating(
            winner_rating, loser_rating, won=True
        )
        loser_new, loser_delta = self.calculate_new_rating(
            loser_rating, winner_rating, won=False
        )
        
        return winner_new, winner_delta, loser_new, loser_delta
    
    @staticmethod
    def get_rating_difference_text(delta: int) -> str:
        """
        Get human-readable text for rating change.
        
        Args:
            delta: Rating change amount
            
        Returns:
            Formatted text with emoji
        """
        if delta > 0:
            return f"📈 +{delta}"
        elif delta < 0:
            return f"📉 {delta}"
        else:
            return "➡️ 0"


# Global calculator instance
elo_calculator = EloCalculator()
