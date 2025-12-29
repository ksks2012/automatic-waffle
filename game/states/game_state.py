"""
Game state - Main gameplay screen
"""

import pygame
from game.core.state_manager import GameState
from game.core.turn_system import TurnSystem
from game.ui.components import Button, HeroPanel, TurnPanel
from game.constants import (
    WHITE, BLACK, SCREEN_WIDTH, SCREEN_HEIGHT,
    PANEL_WIDTH, PANEL_PADDING, BUTTON_WIDTH, BUTTON_HEIGHT,
    STATE_GAME_OVER, TURN_AI
)


class GamePlayState(GameState):
    """Main gameplay state"""
    
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.turn_system = TurnSystem()
        self.turn_system.register_listener(self)
        
        # UI components
        self.hero_panel = None
        self.turn_panel = None
        self.end_turn_button = None
        self.menu_button = None
        
        # AI timer
        self.ai_turn_timer = 0
        self.ai_turn_delay = 1.5  # seconds
        
        self._create_ui()
    
    def _create_ui(self):
        """Create UI components"""
        # Hero panel (left side)
        self.hero_panel = HeroPanel(
            PANEL_PADDING,
            PANEL_PADDING,
            PANEL_WIDTH,
            250
        )
        
        # Turn panel (left side, below hero panel)
        self.turn_panel = TurnPanel(
            PANEL_PADDING,
            PANEL_PADDING * 2 + 250,
            PANEL_WIDTH,
            200
        )
        
        # End turn button
        self.end_turn_button = Button(
            PANEL_PADDING,
            SCREEN_HEIGHT - PANEL_PADDING - BUTTON_HEIGHT,
            PANEL_WIDTH,
            BUTTON_HEIGHT,
            "End Turn",
            self._on_end_turn
        )
        
        # Menu button
        self.menu_button = Button(
            SCREEN_WIDTH - PANEL_WIDTH - PANEL_PADDING,
            PANEL_PADDING,
            PANEL_WIDTH,
            BUTTON_HEIGHT,
            "Back to Menu",
            self._on_back_to_menu
        )
    
    def _on_end_turn(self):
        """End turn callback"""
        if self.turn_system.is_player_turn():
            self.turn_system.next_turn()
            self.ai_turn_timer = 0
    
    def _on_back_to_menu(self):
        """Back to menu callback"""
        from game.constants import STATE_MENU
        self.state_manager.change_state(STATE_MENU)
    
    def on_turn_changed(self, turn_type, turn_number):
        """Callback when turn changes"""
        self.turn_panel.update_turn(self.turn_system.get_turn_info())
        print(f"Turn changed to: {turn_type}, Turn #{turn_number}")
    
    def on_enter(self):
        """Called when entering game state"""
        print("Entered game state")
        self.turn_system.reset()
        self.ai_turn_timer = 0
        self.turn_panel.update_turn(self.turn_system.get_turn_info())
    
    def on_exit(self):
        """Called when exiting game state"""
        print("Exited game state")
    
    def handle_event(self, event):
        """Handle input events"""
        self.end_turn_button.handle_event(event)
        self.menu_button.handle_event(event)
        
        # Test: Space to end turn
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and self.turn_system.is_player_turn():
                self._on_end_turn()
    
    def update(self, dt):
        """Update game logic"""
        # AI turn auto-advance
        if self.turn_system.is_ai_turn():
            self.ai_turn_timer += dt
            if self.ai_turn_timer >= self.ai_turn_delay:
                print("AI turn completed")
                self.turn_system.next_turn()
                self.ai_turn_timer = 0
    
    def render(self, screen):
        """Render game"""
        screen.fill(BLACK)
        
        # Render panels
        self.hero_panel.render(screen)
        self.turn_panel.render(screen)
        
        # Render buttons
        if self.turn_system.is_player_turn():
            self.end_turn_button.render(screen)
        self.menu_button.render(screen)
        
        # Render game area (placeholder)
        game_area_x = PANEL_WIDTH + PANEL_PADDING * 2
        game_area_y = PANEL_PADDING + BUTTON_HEIGHT + 20
        game_area_width = SCREEN_WIDTH - PANEL_WIDTH * 2 - PANEL_PADDING * 4
        game_area_height = SCREEN_HEIGHT - PANEL_PADDING * 2 - BUTTON_HEIGHT - 20
        
        from game.constants import DARK_GRAY
        pygame.draw.rect(screen, DARK_GRAY, 
                        (game_area_x, game_area_y, game_area_width, game_area_height))
        pygame.draw.rect(screen, WHITE, 
                        (game_area_x, game_area_y, game_area_width, game_area_height), 2)
        
        # Placeholder text
        font = pygame.font.Font(None, 48)
        text = font.render("Game Board Area", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(text, text_rect)
        
        # Instructions
        inst_font = pygame.font.Font(None, 24)
        inst_text = inst_font.render("Press SPACE or 'End Turn' button to end your turn", True, WHITE)
        inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(inst_text, inst_rect)
