"""
Game Over state - End game screen
"""

import pygame
from game.core.state_manager import GameState
from game.ui.components import Button
from game.constants import (
    WHITE, BLACK, RED, SCREEN_WIDTH, SCREEN_HEIGHT,
    BUTTON_WIDTH, BUTTON_HEIGHT, STATE_GAME, STATE_MENU
)


class GameOverState(GameState):
    """Game over state"""
    
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.title_font = pygame.font.Font(None, 72)
        self.text_font = pygame.font.Font(None, 36)
        self.buttons = []
        self.victory = False
        self._create_buttons()
    
    def _create_buttons(self):
        """Create game over buttons"""
        center_x = SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2
        start_y = SCREEN_HEIGHT // 2 + 50
        
        # Restart button
        restart_btn = Button(
            center_x, start_y,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "Play Again",
            self._on_restart
        )
        
        # Menu button
        menu_btn = Button(
            center_x, start_y + BUTTON_HEIGHT + 20,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "Main Menu",
            self._on_menu
        )
        
        self.buttons = [restart_btn, menu_btn]
    
    def _on_restart(self):
        """Restart game callback"""
        self.state_manager.change_state(STATE_GAME)
    
    def _on_menu(self):
        """Go to menu callback"""
        self.state_manager.change_state(STATE_MENU)
    
    def set_victory(self, victory):
        """Set victory status"""
        self.victory = victory
    
    def on_enter(self):
        """Called when entering game over state"""
        print("Entered game over state")
    
    def on_exit(self):
        """Called when exiting game over state"""
        print("Exited game over state")
    
    def handle_event(self, event):
        """Handle input events"""
        for button in self.buttons:
            button.handle_event(event)
    
    def update(self, dt):
        """Update game over logic"""
        pass
    
    def render(self, screen):
        """Render game over screen"""
        from game.constants import GOLD
        screen.fill(BLACK)
        
        # Title
        title_color = GOLD if self.victory else RED
        title_text = "VICTORY!" if self.victory else "GAME OVER"
        title_surface = self.title_font.render(title_text, True, title_color)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title_surface, title_rect)
        
        # Message
        message = "You conquered the tower!" if self.victory else "Better luck next time..."
        message_surface = self.text_font.render(message, True, WHITE)
        message_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, 250))
        screen.blit(message_surface, message_rect)
        
        # Buttons
        for button in self.buttons:
            button.render(screen)
