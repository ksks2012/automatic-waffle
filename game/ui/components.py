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


class UnitInfoPanel(Panel):
    """Panel displaying selected unit information"""
    
    def __init__(self, x, y, width, height):
        from game.constants import PANEL_BG
        super().__init__(x, y, width, height, PANEL_BG)
        self.unit = None
    
    def update_unit(self, unit):
        """Update displayed unit"""
        self.unit = unit
    
    def clear(self):
        """Clear unit display"""
        self.unit = None
    
    def render(self, screen):
        """Render unit info panel"""
        super().render(screen)
        
        padding = 20
        x = self.rect.x + padding
        y = self.rect.y + padding
        
        # Title
        y += self.render_text(screen, "UNIT INFO", x, y, self.title_font)
        y += 10
        
        if self.unit:
            from game.constants import BLUE, RED
            from game.entities.unit import UnitType
            color = BLUE if self.unit.unit_type == UnitType.PLAYER else RED
            
            # Unit info
            y += self.render_text(screen, f"Name: {self.unit.name}", x, y, color=color)
            y += 5
            y += self.render_text(screen, f"Type: {self.unit.unit_type.upper()}", x, y)
            y += 5
            y += self.render_text(screen, f"HP: {self.unit.hp}/{self.unit.max_hp}", x, y)
            y += 10
            
            # Stats
            y += self.render_text(screen, "--- Stats ---", x, y)
            y += 5
            y += self.render_text(screen, f"Attack: {self.unit.attack}", x, y)
            y += 5
            y += self.render_text(screen, f"Defense: {self.unit.defense}", x, y)
            y += 5
            y += self.render_text(screen, f"Movement: {self.unit.movement}", x, y)
            y += 5
            y += self.render_text(screen, f"Range: {self.unit.attack_range}", x, y)
            y += 10
            
            # Status
            y += self.render_text(screen, "--- Status ---", x, y)
            y += 5
            moved_status = "Yes" if self.unit.has_moved else "No"
            attacked_status = "Yes" if self.unit.has_attacked else "No"
            y += self.render_text(screen, f"Moved: {moved_status}", x, y)
            y += 5
            y += self.render_text(screen, f"Attacked: {attacked_status}", x, y)
        else:
            y += self.render_text(screen, "No unit selected", x, y)


class CombatLogPanel(Panel):
    """Panel displaying combat log messages"""
    
    def __init__(self, x, y, width, height):
        from game.constants import PANEL_BG
        super().__init__(x, y, width, height, PANEL_BG)
        self.messages = []
    
    def update_messages(self, messages):
        """Update combat log messages"""
        self.messages = messages
    
    def render(self, screen):
        """Render combat log panel"""
        super().render(screen)
        
        padding = 15
        x = self.rect.x + padding
        y = self.rect.y + padding
        
        # Title
        y += self.render_text(screen, "COMBAT LOG", x, y, self.title_font)
        y += 10
        
        # Messages
        small_font = pygame.font.Font(None, 20)
        for message in self.messages:
            if y + 25 <= self.rect.y + self.rect.height - padding:
                y += self.render_text(screen, message, x, y, small_font)
                y += 5
