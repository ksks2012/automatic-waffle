"""
Menu state - Main menu screen
"""

import pygame
from game.core.state_manager import GameState
from game.ui.components import Button
from game.constants import (
    WHITE, SCREEN_WIDTH, SCREEN_HEIGHT,
    BUTTON_WIDTH, BUTTON_HEIGHT, STATE_GAME, STATE_MAP, STATE_CODEX
)


class MenuState(GameState):
    """Main menu state"""
    
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.title_font = pygame.font.Font(None, 72)
        self.buttons = []
        self._create_buttons()
    
    def _create_buttons(self):
        """Create menu buttons"""
        center_x = SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2
        start_y = SCREEN_HEIGHT // 2 - 80
        
        # Start battle button
        start_btn = Button(
            center_x, start_y,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "Start Battle",
            self._on_start_game
        )
        
        # Map button
        map_btn = Button(
            center_x, start_y + BUTTON_HEIGHT + 20,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "View Map",
            self._on_view_map
        )
        
        # Codex button
        codex_btn = Button(
            center_x, start_y + (BUTTON_HEIGHT + 20) * 2,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "Codex",
            self._on_view_codex
        )
        
        # Quit button
        quit_btn = Button(
            center_x, start_y + (BUTTON_HEIGHT + 20) * 3,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "Quit",
            self._on_quit
        )
        
        self.buttons = [start_btn, map_btn, codex_btn, quit_btn]
    
    def _on_start_game(self):
        """Start game callback"""
        self.state_manager.change_state(STATE_GAME)
    
    def _on_view_map(self):
        """View map callback"""
        self.state_manager.change_state(STATE_MAP)
    
    def _on_view_codex(self):
        """View codex callback"""
        self.state_manager.change_state(STATE_CODEX)
    
    def _on_quit(self):
        """Quit game callback"""
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def on_enter(self):
        """Called when entering menu state"""
        print("Entered menu state")
    
    def on_exit(self):
        """Called when exiting menu state"""
        print("Exited menu state")
    
    def handle_event(self, event):
        """Handle input events"""
        for button in self.buttons:
            button.handle_event(event)
    
    def update(self, dt):
        """Update menu logic"""
        pass
    
    def render(self, screen):
        """Render menu"""
        from game.constants import BLACK, GOLD
        screen.fill(BLACK)
        
        # Title
        title_text = self.title_font.render("Hero Tower", True, GOLD)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle_font = pygame.font.Font(None, 36)
        subtitle_text = subtitle_font.render("A Roguelike Adventure", True, WHITE)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, 220))
        screen.blit(subtitle_text, subtitle_rect)
        
        # Buttons
        for button in self.buttons:
            button.render(screen)
