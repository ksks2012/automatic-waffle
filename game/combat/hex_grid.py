"""
Hexagonal grid system using axial coordinates
Reference: https://www.redblobgames.com/grids/hexagons/
"""

import pygame
import math
from typing import Tuple, List, Set, Optional


class HexCell:
    """Represents a single hexagonal cell"""
    
    def __init__(self, q: int, r: int):
        """
        Initialize hex cell with axial coordinates
        q: column coordinate
        r: row coordinate
        """
        self.q = q
        self.r = r
        self.s = -q - r  # Cube coordinate constraint: q + r + s = 0
        
    def __eq__(self, other):
        return isinstance(other, HexCell) and self.q == other.q and self.r == other.r
    
    def __lt__(self, other):
        """Less than comparison for heapq"""
        if not isinstance(other, HexCell):
            return NotImplemented
        return (self.q, self.r) < (other.q, other.r)
    
    def __hash__(self):
        return hash((self.q, self.r))
    
    def __repr__(self):
        return f"HexCell(q={self.q}, r={self.r})"
    
    def distance(self, other: 'HexCell') -> int:
        """Calculate distance to another hex cell"""
        return (abs(self.q - other.q) + abs(self.r - other.r) + abs(self.s - other.s)) // 2
    
    def neighbors(self) -> List['HexCell']:
        """Get all 6 neighboring cells"""
        directions = [
            (1, 0), (1, -1), (0, -1),
            (-1, 0), (-1, 1), (0, 1)
        ]
        return [HexCell(self.q + dq, self.r + dr) for dq, dr in directions]


class HexGrid:
    """Hexagonal grid for combat"""
    
    # Using flat-top hexagons
    SQRT3 = math.sqrt(3)
    
    def __init__(self, width: int, height: int, hex_size: int, offset_x: int, offset_y: int):
        """
        Initialize hex grid
        width: number of hexes in width
        height: number of hexes in height
        hex_size: radius of hexagon
        offset_x, offset_y: screen position offset
        """
        self.width = width
        self.height = height
        self.hex_size = hex_size
        self.offset_x = offset_x
        self.offset_y = offset_y
        
        # Store valid cells
        self.cells: Set[HexCell] = set()
        self._generate_rectangular_grid()
        
        # Visual properties
        self.line_color = (100, 100, 100)
        self.line_width = 2
        
    def _generate_rectangular_grid(self):
        """Generate a rectangular grid of hexes"""
        for r in range(self.height):
            r_offset = r // 2
            for q in range(-r_offset, self.width - r_offset):
                self.cells.add(HexCell(q, r))
    
    def is_valid_cell(self, cell: HexCell) -> bool:
        """Check if a cell is within the grid"""
        return cell in self.cells
    
    def hex_to_pixel(self, cell: HexCell) -> Tuple[float, float]:
        """Convert hex coordinates to pixel coordinates (pointy-top orientation)"""
        x = self.hex_size * (self.SQRT3 * cell.q + self.SQRT3/2 * cell.r)
        y = self.hex_size * (3/2 * cell.r)
        return (x + self.offset_x, y + self.offset_y)
    
    def pixel_to_hex(self, x: float, y: float) -> HexCell:
        """Convert pixel coordinates to hex coordinates (pointy-top orientation)"""
        # Adjust for offset
        x -= self.offset_x
        y -= self.offset_y
        
        # Convert to fractional axial coordinates
        q = (self.SQRT3/3 * x - 1/3 * y) / self.hex_size
        r = (2/3 * y) / self.hex_size
        
        # Round to nearest hex
        return self._round_hex(q, r)
    
    def _round_hex(self, q: float, r: float) -> HexCell:
        """Round fractional hex coordinates to nearest hex"""
        s = -q - r
        
        rq = round(q)
        rr = round(r)
        rs = round(s)
        
        q_diff = abs(rq - q)
        r_diff = abs(rr - r)
        s_diff = abs(rs - s)
        
        if q_diff > r_diff and q_diff > s_diff:
            rq = -rr - rs
        elif r_diff > s_diff:
            rr = -rq - rs
        
        return HexCell(rq, rr)
    
    def get_hex_corners(self, cell: HexCell) -> List[Tuple[float, float]]:
        """Get the 6 corner points of a hex for drawing (pointy-top orientation)"""
        center_x, center_y = self.hex_to_pixel(cell)
        corners = []
        
        for i in range(6):
            angle_deg = 60 * i + 30  # Pointy-top orientation (30 degree offset)
            angle_rad = math.pi / 180 * angle_deg
            corner_x = center_x + self.hex_size * math.cos(angle_rad)
            corner_y = center_y + self.hex_size * math.sin(angle_rad)
            corners.append((corner_x, corner_y))
        
        return corners
    
    def get_cells_in_range(self, center: HexCell, range_distance: int) -> List[HexCell]:
        """Get all cells within a certain range"""
        results = []
        for cell in self.cells:
            if center.distance(cell) <= range_distance:
                results.append(cell)
        return results
    
    def get_line(self, start: HexCell, end: HexCell) -> List[HexCell]:
        """Get cells along a line from start to end"""
        distance = start.distance(end)
        if distance == 0:
            return [start]
        
        results = []
        for i in range(distance + 1):
            t = i / distance
            q = start.q * (1 - t) + end.q * t
            r = start.r * (1 - t) + end.r * t
            results.append(self._round_hex(q, r))
        
        return results
    
    def render(self, screen: pygame.Surface, highlighted: Optional[List[HexCell]] = None,
               highlight_color: Tuple[int, int, int] = (100, 150, 255, 100)):
        """Render the hex grid"""
        # Draw highlighted cells first
        if highlighted:
            for cell in highlighted:
                if self.is_valid_cell(cell):
                    corners = self.get_hex_corners(cell)
                    # Create a transparent surface for highlight
                    s = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
                    pygame.draw.polygon(s, highlight_color, corners)
                    screen.blit(s, (0, 0))
        
        # Draw grid lines
        for cell in self.cells:
            corners = self.get_hex_corners(cell)
            pygame.draw.polygon(screen, self.line_color, corners, self.line_width)
    
    def render_cell(self, screen: pygame.Surface, cell: HexCell, 
                   color: Tuple[int, int, int], alpha: int = 255):
        """Render a single cell with color"""
        if not self.is_valid_cell(cell):
            return
        
        corners = self.get_hex_corners(cell)
        if alpha < 255:
            # Create transparent surface
            s = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
            pygame.draw.polygon(s, (*color, alpha), corners)
            screen.blit(s, (0, 0))
        else:
            pygame.draw.polygon(screen, color, corners)
        
        # Draw border
        pygame.draw.polygon(screen, self.line_color, corners, self.line_width)
