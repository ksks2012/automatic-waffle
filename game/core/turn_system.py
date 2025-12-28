"""
Turn system for managing player and AI turns
"""

from game.constants import TURN_PLAYER, TURN_AI


class TurnSystem:
    """Manages turn-based gameplay"""
    
    def __init__(self):
        self.current_turn = TURN_PLAYER
        self.turn_number = 1
        self.actions_remaining = 1
        self.turn_listeners = []
        
    def register_listener(self, listener):
        """Register a listener for turn events"""
        self.turn_listeners.append(listener)
        
    def next_turn(self):
        """Advance to next turn"""
        if self.current_turn == TURN_PLAYER:
            self.current_turn = TURN_AI
            self._notify_turn_change()
        else:
            self.current_turn = TURN_PLAYER
            self.turn_number += 1
            self.actions_remaining = 1
            self._notify_turn_change()
    
    def is_player_turn(self):
        """Check if it's player's turn"""
        return self.current_turn == TURN_PLAYER
    
    def is_ai_turn(self):
        """Check if it's AI's turn"""
        return self.current_turn == TURN_AI
    
    def use_action(self):
        """Use one action in current turn"""
        if self.actions_remaining > 0:
            self.actions_remaining -= 1
            return True
        return False
    
    def has_actions_remaining(self):
        """Check if there are actions remaining"""
        return self.actions_remaining > 0
    
    def reset(self):
        """Reset turn system"""
        self.current_turn = TURN_PLAYER
        self.turn_number = 1
        self.actions_remaining = 1
        self._notify_turn_change()
    
    def _notify_turn_change(self):
        """Notify all listeners of turn change"""
        for listener in self.turn_listeners:
            listener.on_turn_changed(self.current_turn, self.turn_number)
    
    def get_turn_info(self):
        """Get current turn information"""
        return {
            'turn_type': self.current_turn,
            'turn_number': self.turn_number,
            'actions_remaining': self.actions_remaining
        }
