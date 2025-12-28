"""
Game state manager
Handles transitions between different game states (menu, gameplay, game over)
"""

from game.constants import STATE_MENU


class GameStateManager:
    """Manages game state transitions"""
    
    def __init__(self):
        self.current_state = STATE_MENU
        self.states = {}
        
    def register_state(self, state_name, state_obj):
        """Register a game state"""
        self.states[state_name] = state_obj
        
    def change_state(self, new_state):
        """Change to a new state"""
        if new_state in self.states:
            # Exit current state if it exists
            if self.current_state in self.states:
                self.states[self.current_state].on_exit()
            
            # Enter new state
            self.current_state = new_state
            self.states[self.current_state].on_enter()
        else:
            raise ValueError(f"State {new_state} not registered")
    
    def update(self, dt):
        """Update current state"""
        if self.current_state in self.states:
            self.states[self.current_state].update(dt)
    
    def handle_event(self, event):
        """Handle event in current state"""
        if self.current_state in self.states:
            self.states[self.current_state].handle_event(event)
    
    def render(self, screen):
        """Render current state"""
        if self.current_state in self.states:
            self.states[self.current_state].render(screen)


class GameState:
    """Base class for game states"""
    
    def __init__(self, state_manager):
        self.state_manager = state_manager
    
    def on_enter(self):
        """Called when entering this state"""
        pass
    
    def on_exit(self):
        """Called when exiting this state"""
        pass
    
    def update(self, dt):
        """Update state logic"""
        pass
    
    def handle_event(self, event):
        """Handle input events"""
        pass
    
    def render(self, screen):
        """Render state"""
        pass
