"""
Combat manager for handling battles
"""

from typing import List, Set, Optional, Tuple
from game.combat.hex_grid import HexCell, HexGrid
from game.entities.unit import Unit, UnitType
from game.combat.pathfinding import PathFinder
import random


class CombatResult:
    """Result of a combat action"""
    
    def __init__(self, attacker: Unit, defender: Unit, damage: int, defender_killed: bool):
        self.attacker = attacker
        self.defender = defender
        self.damage = damage
        self.defender_killed = defender_killed
        self.message = self._generate_message()
    
    def _generate_message(self) -> str:
        """Generate combat message"""
        msg = f"{self.attacker.name} attacks {self.defender.name} for {self.damage} damage"
        if self.defender_killed:
            msg += f" (KILLED!)"
        return msg


class CombatManager:
    """Manages combat state and actions"""
    
    def __init__(self, grid: HexGrid):
        self.grid = grid
        self.units: List[Unit] = []
        self.selected_unit: Optional[Unit] = None
        self.combat_log: List[str] = []
        
    def add_unit(self, unit: Unit, cell: HexCell) -> bool:
        """Add a unit to the combat"""
        if not self.grid.is_valid_cell(cell):
            return False
        
        # Check if cell is occupied
        if self.get_unit_at(cell) is not None:
            return False
        
        unit.place_on_grid(cell)
        self.units.append(unit)
        return True
    
    def remove_unit(self, unit: Unit):
        """Remove a unit from combat"""
        if unit in self.units:
            self.units.remove(unit)
        if self.selected_unit == unit:
            self.selected_unit = None
    
    def get_unit_at(self, cell: HexCell) -> Optional[Unit]:
        """Get unit at a specific cell"""
        for unit in self.units:
            if unit.cell == cell and unit.is_alive():
                return unit
        return None
    
    def get_occupied_cells(self, exclude: Optional[Unit] = None) -> Set[HexCell]:
        """Get all cells occupied by units"""
        occupied = set()
        for unit in self.units:
            if unit.is_alive() and unit.cell and unit != exclude:
                occupied.add(unit.cell)
        return occupied
    
    def get_player_units(self) -> List[Unit]:
        """Get all living player units"""
        return [u for u in self.units if u.unit_type == UnitType.PLAYER and u.is_alive()]
    
    def get_enemy_units(self) -> List[Unit]:
        """Get all living enemy units"""
        return [u for u in self.units if u.unit_type == UnitType.ENEMY and u.is_alive()]
    
    def select_unit(self, cell: HexCell) -> Optional[Unit]:
        """Select a unit at cell"""
        unit = self.get_unit_at(cell)
        if unit and unit.is_alive():
            self.selected_unit = unit
            return unit
        return None
    
    def deselect_unit(self):
        """Deselect current unit"""
        self.selected_unit = None
    
    def get_movement_range(self, unit: Unit) -> Set[HexCell]:
        """Get valid movement cells for a unit"""
        if not unit.can_move() or unit.cell is None:
            return set()
        
        blocked = self.get_occupied_cells(exclude=unit)
        return PathFinder.get_movement_range(self.grid, unit.cell, unit.movement, blocked)
    
    def get_attack_range(self, unit: Unit) -> Set[HexCell]:
        """Get valid attack cells for a unit"""
        if not unit.can_attack() or unit.cell is None:
            return set()
        
        return PathFinder.get_attack_range(self.grid, unit.cell, unit.attack_range)
    
    def can_move_to(self, unit: Unit, target: HexCell) -> bool:
        """Check if unit can move to target cell"""
        if not unit.can_move():
            return False
        
        movement_range = self.get_movement_range(unit)
        return target in movement_range
    
    def move_unit(self, unit: Unit, target: HexCell) -> bool:
        """Move unit to target cell"""
        if not self.can_move_to(unit, target):
            return False
        
        unit.cell = target
        unit.has_moved = True
        self.log_message(f"{unit.name} moved")
        return True
    
    def can_attack(self, attacker: Unit, target: HexCell) -> bool:
        """Check if attacker can attack target cell"""
        if not attacker.can_attack() or attacker.cell is None:
            return False
        
        defender = self.get_unit_at(target)
        if defender is None or not defender.is_alive():
            return False
        
        # Cannot attack friendly units
        if attacker.unit_type == defender.unit_type:
            return False
        
        # Check range
        attack_range = self.get_attack_range(attacker)
        return target in attack_range
    
    def execute_attack(self, attacker: Unit, target: HexCell) -> Optional[CombatResult]:
        """Execute an attack"""
        if not self.can_attack(attacker, target):
            return None
        
        defender = self.get_unit_at(target)
        if defender is None:
            return None
        
        # Calculate damage with some randomness
        base_damage = attacker.attack
        damage_variance = random.randint(-2, 2)
        total_damage = max(1, base_damage + damage_variance)
        
        # Apply damage
        actual_damage = defender.take_damage(total_damage)
        attacker.has_attacked = True
        
        # Check if defender died
        defender_killed = not defender.is_alive()
        if defender_killed:
            self.log_message(f"{attacker.name} killed {defender.name}!")
        else:
            self.log_message(f"{attacker.name} dealt {actual_damage} damage to {defender.name}")
        
        result = CombatResult(attacker, defender, actual_damage, defender_killed)
        return result
    
    def reset_all_units_turn(self):
        """Reset turn state for all units"""
        for unit in self.units:
            unit.reset_turn()
    
    def reset_player_units_turn(self):
        """Reset turn state for player units only"""
        for unit in self.get_player_units():
            unit.reset_turn()
    
    def reset_enemy_units_turn(self):
        """Reset turn state for enemy units only"""
        for unit in self.get_enemy_units():
            unit.reset_turn()
    
    def is_battle_over(self) -> Tuple[bool, Optional[str]]:
        """
        Check if battle is over
        Returns: (is_over, winner)
        """
        player_alive = len(self.get_player_units()) > 0
        enemy_alive = len(self.get_enemy_units()) > 0
        
        if not player_alive and not enemy_alive:
            return True, "draw"
        elif not enemy_alive:
            return True, UnitType.PLAYER
        elif not player_alive:
            return True, UnitType.ENEMY
        
        return False, None
    
    def log_message(self, message: str):
        """Add message to combat log"""
        self.combat_log.append(message)
        print(f"[Combat] {message}")
    
    def get_recent_log(self, count: int = 5) -> List[str]:
        """Get recent combat log messages"""
        return self.combat_log[-count:] if self.combat_log else []
    
    def clear_log(self):
        """Clear combat log"""
        self.combat_log.clear()
