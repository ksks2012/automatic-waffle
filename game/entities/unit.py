"""
Unit base class for combat units
"""

import pygame
from typing import Optional, Tuple
from game.combat.hex_grid import HexCell


class UnitType:
    """Unit type enumeration"""
    PLAYER = "player"
    ENEMY = "enemy"


class Unit:
    """Base class for combat units"""
    
    def __init__(self, name: str, unit_type: str, hp: int, attack: int, 
                 defense: int, movement: int, attack_range: int = 1):
        """
        Initialize a unit
        name: unit name
        unit_type: PLAYER or ENEMY
        hp: hit points
        attack: attack power
        defense: defense value
        movement: movement range per turn
        attack_range: attack range in hexes
        """
        self.name = name
        self.unit_type = unit_type
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.movement = movement
        self.attack_range = attack_range
        
        # Position on grid
        self.cell: Optional[HexCell] = None
        
        # Turn state
        self.has_moved = False
        self.has_attacked = False
        
        # Visual properties
        self.color = self._get_color()
        self.size_ratio = 0.7  # Ratio of hex size
        
    def _get_color(self) -> Tuple[int, int, int]:
        """Get unit color based on type"""
        if self.unit_type == UnitType.PLAYER:
            return (50, 150, 255)  # Blue
        else:
            return (255, 50, 50)   # Red
    
    def place_on_grid(self, cell: HexCell):
        """Place unit on a hex cell"""
        self.cell = cell
    
    def reset_turn(self):
        """Reset turn state"""
        self.has_moved = False
        self.has_attacked = False
    
    def can_move(self) -> bool:
        """Check if unit can move"""
        return not self.has_moved and self.is_alive()
    
    def can_attack(self) -> bool:
        """Check if unit can attack"""
        return not self.has_attacked and self.is_alive()
    
    def is_alive(self) -> bool:
        """Check if unit is alive"""
        return self.hp > 0
    
    def take_damage(self, damage: int) -> int:
        """
        Take damage, return actual damage dealt
        damage: incoming damage
        """
        # Apply defense
        actual_damage = max(1, damage - self.defense)
        self.hp = max(0, self.hp - actual_damage)
        return actual_damage
    
    def heal(self, amount: int):
        """Heal the unit"""
        self.hp = min(self.max_hp, self.hp + amount)
    
    def get_hp_percentage(self) -> float:
        """Get HP as percentage"""
        return self.hp / self.max_hp if self.max_hp > 0 else 0.0
    
    def render(self, screen: pygame.Surface, hex_grid, selected: bool = False):
        """
        Render the unit on screen
        screen: pygame surface
        hex_grid: HexGrid instance
        selected: whether this unit is selected
        """
        if self.cell is None or not self.is_alive():
            return
        
        # Get hex center position
        center_x, center_y = hex_grid.hex_to_pixel(self.cell)
        radius = int(hex_grid.hex_size * self.size_ratio)
        
        # Draw selection ring
        if selected:
            pygame.draw.circle(screen, (255, 255, 0), 
                             (int(center_x), int(center_y)), radius + 5, 3)
        
        # Draw unit circle
        pygame.draw.circle(screen, self.color, 
                         (int(center_x), int(center_y)), radius)
        pygame.draw.circle(screen, (255, 255, 255), 
                         (int(center_x), int(center_y)), radius, 2)
        
        # Draw HP bar
        self._render_hp_bar(screen, center_x, center_y - radius - 10, radius * 2)
        
        # Draw name
        font = pygame.font.Font(None, 20)
        text = font.render(self.name[:3], True, (255, 255, 255))
        text_rect = text.get_rect(center=(int(center_x), int(center_y)))
        screen.blit(text, text_rect)
    
    def _render_hp_bar(self, screen: pygame.Surface, x: float, y: float, width: int):
        """Render HP bar above unit"""
        bar_height = 5
        hp_percent = self.get_hp_percentage()
        
        # Background
        pygame.draw.rect(screen, (100, 100, 100), 
                        (int(x - width//2), int(y), width, bar_height))
        
        # HP fill
        if hp_percent > 0.5:
            color = (0, 255, 0)  # Green
        elif hp_percent > 0.25:
            color = (255, 255, 0)  # Yellow
        else:
            color = (255, 0, 0)  # Red
        
        fill_width = int(width * hp_percent)
        if fill_width > 0:
            pygame.draw.rect(screen, color, 
                           (int(x - width//2), int(y), fill_width, bar_height))
        
        # Border
        pygame.draw.rect(screen, (255, 255, 255), 
                        (int(x - width//2), int(y), width, bar_height), 1)
    
    def __repr__(self):
        return f"{self.name} ({self.unit_type}): HP={self.hp}/{self.max_hp}, ATK={self.attack}, DEF={self.defense}"


# Predefined unit templates
def create_warrior(unit_type: str) -> Unit:
    """Create a warrior unit"""
    name = "Warrior" if unit_type == UnitType.PLAYER else "Goblin"
    return Unit(name, unit_type, hp=30, attack=8, defense=3, movement=3, attack_range=1)


def create_archer(unit_type: str) -> Unit:
    """Create an archer unit"""
    name = "Archer" if unit_type == UnitType.PLAYER else "Skeleton"
    return Unit(name, unit_type, hp=20, attack=10, defense=1, movement=2, attack_range=3)


def create_knight(unit_type: str) -> Unit:
    """Create a knight unit"""
    name = "Knight" if unit_type == UnitType.PLAYER else "Orc"
    return Unit(name, unit_type, hp=40, attack=12, defense=5, movement=2, attack_range=1)
