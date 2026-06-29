"""Tournament bracket generation and management."""
import random
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass


@dataclass
class BracketMatch:
    """Represents a single match in the bracket."""
    round_number: int
    match_number: int
    player1_id: Optional[int]
    player2_id: Optional[int]
    player1_seed: Optional[int] = None
    player2_seed: Optional[int] = None
    
    @property
    def is_bye(self) -> bool:
        """Check if this is a bye match."""
        return self.player1_id is None or self.player2_id is None


class BracketGenerator:
    """Generate tournament brackets for various formats."""
    
    @staticmethod
    def _next_power_of_two(n: int) -> int:
        """Get next power of 2 greater than or equal to n."""
        power = 1
        while power < n:
            power *= 2
        return power
    
    @staticmethod
    def _calculate_byes(participant_count: int) -> int:
        """Calculate number of byes needed."""
        next_power = BracketGenerator._next_power_of_two(participant_count)
        return next_power - participant_count
    
    def generate_single_elimination(
        self,
        participant_ids: List[int],
        shuffle: bool = True
    ) -> List[BracketMatch]:
        """
        Generate single elimination bracket.
        
        Args:
            participant_ids: List of participant user IDs
            shuffle: Whether to randomly shuffle participants
            
        Returns:
            List of BracketMatch objects for round 1
        """
        if not participant_ids:
            return []
        
        # Shuffle if requested
        if shuffle:
            participant_ids = participant_ids.copy()
            random.shuffle(participant_ids)
        
        # Assign seeds
        seeded_participants = list(enumerate(participant_ids, start=1))
        
        # Calculate byes
        bracket_size = self._next_power_of_two(len(participant_ids))
        byes_needed = bracket_size - len(participant_ids)
        
        matches: List[BracketMatch] = []
        match_number = 1
        
        # Generate first round matches
        for i in range(0, len(seeded_participants), 2):
            if i + 1 < len(seeded_participants):
                # Regular match
                seed1, player1 = seeded_participants[i]
                seed2, player2 = seeded_participants[i + 1]
                
                matches.append(BracketMatch(
                    round_number=1,
                    match_number=match_number,
                    player1_id=player1,
                    player2_id=player2,
                    player1_seed=seed1,
                    player2_seed=seed2
                ))
            else:
                # Bye match
                seed1, player1 = seeded_participants[i]
                matches.append(BracketMatch(
                    round_number=1,
                    match_number=match_number,
                    player1_id=player1,
                    player2_id=None,
                    player1_seed=seed1,
                    player2_seed=None
                ))
            
            match_number += 1
        
        return matches
    
    def generate_round_robin(
        self,
        participant_ids: List[int]
    ) -> Dict[int, List[BracketMatch]]:
        """
        Generate round robin schedule.
        
        Args:
            participant_ids: List of participant user IDs
            
        Returns:
            Dictionary mapping round number to list of matches
        """
        if len(participant_ids) < 2:
            return {}
        
        participants = participant_ids.copy()
        
        # If odd number of participants, add a "bye" placeholder
        if len(participants) % 2 == 1:
            participants.append(None)
        
        n = len(participants)
        rounds: Dict[int, List[BracketMatch]] = {}
        
        # Generate rounds using round-robin algorithm
        for round_num in range(n - 1):
            matches: List[BracketMatch] = []
            
            for match_num in range(n // 2):
                home = participants[match_num]
                away = participants[n - 1 - match_num]
                
                # Skip if either is a bye
                if home is not None and away is not None:
                    matches.append(BracketMatch(
                        round_number=round_num + 1,
                        match_number=match_num + 1,
                        player1_id=home,
                        player2_id=away
                    ))
            
            rounds[round_num + 1] = matches
            
            # Rotate participants (keep first fixed)
            participants = [participants[0]] + [participants[-1]] + participants[1:-1]
        
        return rounds
    
    def generate_group_stage(
        self,
        participant_ids: List[int],
        num_groups: int = 4
    ) -> Dict[int, List[int]]:
        """
        Generate group stage distribution.
        
        Args:
            participant_ids: List of participant user IDs
            num_groups: Number of groups
            
        Returns:
            Dictionary mapping group number to list of participant IDs
        """
        participants = participant_ids.copy()
        random.shuffle(participants)
        
        groups: Dict[int, List[int]] = {i: [] for i in range(1, num_groups + 1)}
        
        for idx, participant in enumerate(participants):
            group_num = (idx % num_groups) + 1
            groups[group_num].append(participant)
        
        return groups
    
    def calculate_total_rounds(self, participant_count: int) -> int:
        """
        Calculate total number of rounds for single elimination.
        
        Args:
            participant_count: Number of participants
            
        Returns:
            Number of rounds needed
        """
        if participant_count <= 1:
            return 0
        
        bracket_size = self._next_power_of_two(participant_count)
        rounds = 0
        while bracket_size > 1:
            rounds += 1
            bracket_size //= 2
        
        return rounds
    
    def generate_next_round(
        self,
        previous_matches: List[Tuple[int, int]],  # List of (match_number, winner_id)
        current_round: int
    ) -> List[BracketMatch]:
        """
        Generate next round matches based on previous round results.
        
        Args:
            previous_matches: List of tuples (match_number, winner_id) from previous round
            current_round: The round number to generate
            
        Returns:
            List of BracketMatch objects for the next round
        """
        # Sort by match number
        sorted_matches = sorted(previous_matches, key=lambda x: x[0])
        winners = [winner_id for _, winner_id in sorted_matches]
        
        matches: List[BracketMatch] = []
        match_number = 1
        
        # Pair up winners
        for i in range(0, len(winners), 2):
            if i + 1 < len(winners):
                matches.append(BracketMatch(
                    round_number=current_round,
                    match_number=match_number,
                    player1_id=winners[i],
                    player2_id=winners[i + 1]
                ))
            else:
                # Odd number of winners (shouldn't happen in proper bracket)
                matches.append(BracketMatch(
                    round_number=current_round,
                    match_number=match_number,
                    player1_id=winners[i],
                    player2_id=None
                ))
            
            match_number += 1
        
        return matches


# Global bracket generator instance
bracket_generator = BracketGenerator()
