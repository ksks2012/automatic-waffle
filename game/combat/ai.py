"""
Simple AI for enemy units
"""

from typing import Optional, Tuple, List
from game.entities.unit import Unit, UnitType
from game.combat.hex_grid import HexCell
from game.combat.combat_manager import CombatManager
from game.combat.pathfinding import PathFinder
import random


class SimpleAI:
    """Simple AI for enemy units"""
    
    def __init__(self, combat_manager: CombatManager):
        self.combat = combat_manager
    
    def execute_turn(self):
        """Execute AI turn for all enemy units"""
        enemy_units = self.combat.get_enemy_units()
        
        for unit in enemy_units:
            if not unit.is_alive():
                continue
            
            # Try to attack first
            if unit.can_attack():
                target = self._find_attack_target(unit)
                if target:
                    self.combat.execute_attack(unit, target.cell)
                    continue
            
            # If can't attack, try to move closer to enemies
            if unit.can_move():
                target_cell = self._find_movement_target(unit)
                if target_cell:
                    self.combat.move_unit(unit, target_cell)
                    
                    # Try to attack after moving
                    if unit.can_attack():
                        attack_target = self._find_attack_target(unit)
                        if attack_target:
                            self.combat.execute_attack(unit, attack_target.cell)
    
    def _find_attack_target(self, unit: Unit) -> Optional[Unit]:
        """Find best attack target for unit"""
        if unit.cell is None:
            return None
        
        attack_range = self.combat.get_attack_range(unit)
        player_units = self.combat.get_player_units()
        
        # Find targets in range
        targets_in_range = []
        for target in player_units:
            if target.cell in attack_range:
                targets_in_range.append(target)
        
        if not targets_in_range:
            return None
        
        # Prioritize low HP targets
        targets_in_range.sort(key=lambda u: u.hp)
        return targets_in_range[0]
    
    def _find_movement_target(self, unit: Unit) -> Optional[HexCell]:
        """Find best cell to move to"""
        if unit.cell is None:
            return None
        
        player_units = self.combat.get_player_units()
        if not player_units:
            return None
        
        # Find closest player unit
        closest_enemy = min(player_units, key=lambda u: unit.cell.distance(u.cell))
        
        # Get movement range
        movement_range = self.combat.get_movement_range(unit)
        if not movement_range:
            return None
        
        # Find cell in movement range closest to target
        best_cell = None
        best_distance = float('inf')
        
        for cell in movement_range:
            if cell == unit.cell:
                continue
            
            distance = cell.distance(closest_enemy.cell)
            if distance < best_distance:
                best_distance = distance
                best_cell = cell
        
        return best_cell


class AggressiveAI(SimpleAI):
    """More aggressive AI that prioritizes attacking"""
    
    def _find_attack_target(self, unit: Unit) -> Optional[Unit]:
        """Find attack target, prioritizing high attack enemies"""
        if unit.cell is None:
            return None
        
        attack_range = self.combat.get_attack_range(unit)
        player_units = self.combat.get_player_units()
        
        targets_in_range = []
        for target in player_units:
            if target.cell in attack_range:
                targets_in_range.append(target)
        
        if not targets_in_range:
            return None
        
        # Prioritize high attack targets (threats)
        targets_in_range.sort(key=lambda u: -u.attack)
        return targets_in_range[0]


class DefensiveAI(SimpleAI):
    """Defensive AI that prioritizes survival"""
    
    def execute_turn(self):
        """Execute defensive turn"""
        enemy_units = self.combat.get_enemy_units()
        
        for unit in enemy_units:
            if not unit.is_alive():
                continue
            
            # If low HP, try to retreat
            if unit.get_hp_percentage() < 0.3 and unit.can_move():
                retreat_cell = self._find_retreat_position(unit)
                if retreat_cell:
                    self.combat.move_unit(unit, retreat_cell)
                    continue
            
            # Otherwise, act normally
            if unit.can_attack():
                target = self._find_attack_target(unit)
                if target:
                    self.combat.execute_attack(unit, target.cell)
                    continue
            
            if unit.can_move():
                target_cell = self._find_movement_target(unit)
                if target_cell:
                    self.combat.move_unit(unit, target_cell)
    
    def _find_retreat_position(self, unit: Unit) -> Optional[HexCell]:
        """Find safe position to retreat to"""
        if unit.cell is None:
            return None
        
        player_units = self.combat.get_player_units()
        if not player_units:
            return None
        
        movement_range = self.combat.get_movement_range(unit)
        if not movement_range:
            return None
        
        # Find cell furthest from all enemies
        best_cell = None
        best_total_distance = 0
        
        for cell in movement_range:
            if cell == unit.cell:
                continue
            
            total_distance = sum(cell.distance(enemy.cell) for enemy in player_units)
            
            if total_distance > best_total_distance:
                best_total_distance = total_distance
                best_cell = cell
        
        return best_cell
