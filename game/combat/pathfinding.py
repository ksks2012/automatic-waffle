"""
Pathfinding and movement range calculation for hex grid
"""

from typing import List, Set, Dict, Optional, Tuple
from game.combat.hex_grid import HexCell, HexGrid
import heapq


class PathFinder:
    """Pathfinding utilities for hex grid"""
    
    @staticmethod
    def get_movement_range(grid: HexGrid, start: HexCell, movement: int,
                          blocked_cells: Set[HexCell]) -> Set[HexCell]:
        """
        Get all cells reachable within movement range
        grid: HexGrid instance
        start: starting cell
        movement: maximum movement distance
        blocked_cells: cells that cannot be entered
        """
        if not grid.is_valid_cell(start) or start in blocked_cells:
            return set()
        
        reachable = {start}
        visited = {start: 0}  # cell: distance
        frontier = [(0, start)]
        
        while frontier:
            current_dist, current = heapq.heappop(frontier)
            
            if current_dist > movement:
                continue
            
            for neighbor in current.neighbors():
                if not grid.is_valid_cell(neighbor):
                    continue
                
                if neighbor in blocked_cells:
                    continue
                
                new_dist = current_dist + 1
                
                if neighbor not in visited or new_dist < visited[neighbor]:
                    visited[neighbor] = new_dist
                    if new_dist <= movement:
                        reachable.add(neighbor)
                        heapq.heappush(frontier, (new_dist, neighbor))
        
        return reachable
    
    @staticmethod
    def find_path(grid: HexGrid, start: HexCell, goal: HexCell,
                  blocked_cells: Set[HexCell]) -> Optional[List[HexCell]]:
        """
        Find shortest path using A* algorithm
        grid: HexGrid instance
        start: starting cell
        goal: goal cell
        blocked_cells: cells that cannot be entered
        Returns: list of cells from start to goal, or None if no path
        """
        if not grid.is_valid_cell(start) or not grid.is_valid_cell(goal):
            return None
        
        if start == goal:
            return [start]
        
        if goal in blocked_cells:
            return None
        
        # A* algorithm
        frontier = [(0, start)]
        came_from: Dict[HexCell, Optional[HexCell]] = {start: None}
        cost_so_far: Dict[HexCell, int] = {start: 0}
        
        while frontier:
            _, current = heapq.heappop(frontier)
            
            if current == goal:
                break
            
            for neighbor in current.neighbors():
                if not grid.is_valid_cell(neighbor):
                    continue
                
                if neighbor in blocked_cells and neighbor != goal:
                    continue
                
                new_cost = cost_so_far[current] + 1
                
                if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                    cost_so_far[neighbor] = new_cost
                    priority = new_cost + neighbor.distance(goal)
                    heapq.heappush(frontier, (priority, neighbor))
                    came_from[neighbor] = current
        
        # Reconstruct path
        if goal not in came_from:
            return None
        
        path = []
        current = goal
        while current is not None:
            path.append(current)
            current = came_from[current]
        
        path.reverse()
        return path
    
    @staticmethod
    def get_attack_range(grid: HexGrid, center: HexCell, attack_range: int,
                        blocked_cells: Set[HexCell] = None) -> Set[HexCell]:
        """
        Get all cells within attack range
        grid: HexGrid instance
        center: center cell
        attack_range: attack range in hexes
        blocked_cells: optional cells to exclude
        """
        cells_in_range = set()
        
        for cell in grid.cells:
            distance = center.distance(cell)
            if distance > 0 and distance <= attack_range:
                if blocked_cells is None or cell not in blocked_cells:
                    cells_in_range.add(cell)
        
        return cells_in_range
    
    @staticmethod
    def has_line_of_sight(grid: HexGrid, start: HexCell, end: HexCell,
                         blocked_cells: Set[HexCell]) -> bool:
        """
        Check if there's a clear line of sight between two cells
        grid: HexGrid instance
        start: starting cell
        end: ending cell
        blocked_cells: cells that block sight
        """
        if not grid.is_valid_cell(start) or not grid.is_valid_cell(end):
            return False
        
        line = grid.get_line(start, end)
        
        # Check if any cell in the line (excluding start and end) is blocked
        for i, cell in enumerate(line):
            if i == 0 or i == len(line) - 1:
                continue  # Skip start and end
            if cell in blocked_cells:
                return False
        
        return True
    
    @staticmethod
    def get_neighbors_in_range(grid: HexGrid, center: HexCell, 
                               range_dist: int) -> List[HexCell]:
        """
        Get all valid neighbors within a certain range
        grid: HexGrid instance
        center: center cell
        range_dist: maximum distance
        """
        neighbors = []
        for cell in grid.cells:
            if center.distance(cell) <= range_dist and cell != center:
                neighbors.append(cell)
        return neighbors
