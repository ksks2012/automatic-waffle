"""
UI components for the game
"""

import pygame
from game.constants import (
    WHITE, BLACK, BUTTON_COLOR, BUTTON_HOVER,
    BUTTON_HEIGHT, BUTTON_WIDTH
)


class Button:
    """Interactive button UI element"""
    
    def __init__(self, x, y, width, height, text, callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.is_hovered = False
        self.font = pygame.font.Font(None, 36)
        
    def handle_event(self, event):
        """Handle mouse events"""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered and self.callback:
                self.callback()
                return True
        return False
    
    def render(self, screen):
        """Render the button"""
        color = BUTTON_HOVER if self.is_hovered else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        text_surface = self.font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class Panel:
    """UI panel for displaying information"""
    
    def __init__(self, x, y, width, height, bg_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.bg_color = bg_color
        self.title_font = pygame.font.Font(None, 32)
        self.text_font = pygame.font.Font(None, 24)
        
    def render(self, screen):
        """Render the panel background"""
        pygame.draw.rect(screen, self.bg_color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
    
    def render_text(self, screen, text, x, y, font=None, color=WHITE):
        """Render text on the panel"""
        if font is None:
            font = self.text_font
        text_surface = font.render(text, True, color)
        screen.blit(text_surface, (x, y))
        return text_surface.get_height()


class HeroPanel(Panel):
    """Panel displaying hero information"""
    
    def __init__(self, x, y, width, height):
        from game.constants import PANEL_BG
        super().__init__(x, y, width, height, PANEL_BG)
        self.hero_data = {
            'name': 'Hero',
            'level': 1,
            'hp': 100,
            'max_hp': 100,
            'attack': 10,
            'defense': 5,
        }
    
    def update_hero(self, hero_data):
        """Update hero data"""
        self.hero_data.update(hero_data)
    
    def render(self, screen):
        """Render hero panel"""
        super().render(screen)
        
        padding = 20
        x = self.rect.x + padding
        y = self.rect.y + padding
        
        # Title
        y += self.render_text(screen, "HERO", x, y, self.title_font)
        y += 10
        
        # Hero info
        y += self.render_text(screen, f"Name: {self.hero_data['name']}", x, y)
        y += 5
        y += self.render_text(screen, f"Level: {self.hero_data['level']}", x, y)
        y += 5
        y += self.render_text(screen, f"HP: {self.hero_data['hp']}/{self.hero_data['max_hp']}", x, y)
        y += 5
        y += self.render_text(screen, f"Attack: {self.hero_data['attack']}", x, y)
        y += 5
        y += self.render_text(screen, f"Defense: {self.hero_data['defense']}", x, y)


class TurnPanel(Panel):
    """Panel displaying turn information"""
    
    def __init__(self, x, y, width, height):
        from game.constants import PANEL_BG
        super().__init__(x, y, width, height, PANEL_BG)
        self.turn_info = {
            'turn_type': 'player',
            'turn_number': 1,
            'actions_remaining': 1
        }
    
    def update_turn(self, turn_info):
        """Update turn information"""
        self.turn_info.update(turn_info)
    
    def render(self, screen):
        """Render turn panel"""
        super().render(screen)
        
        padding = 20
        x = self.rect.x + padding
        y = self.rect.y + padding
        
        # Title
        y += self.render_text(screen, "TURN INFO", x, y, self.title_font)
        y += 10
        
        # Turn info
        turn_type = self.turn_info['turn_type'].upper()
        from game.constants import GOLD, RED
        color = GOLD if self.turn_info['turn_type'] == 'player' else RED
        y += self.render_text(screen, f"Current: {turn_type}", x, y, color=color)
        y += 5
        y += self.render_text(screen, f"Turn #: {self.turn_info['turn_number']}", x, y)
        y += 5
        y += self.render_text(screen, f"Actions: {self.turn_info['actions_remaining']}", x, y)
