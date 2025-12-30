"""
Map state - Display and interact with branching map
"""

import pygame
import math
from typing import Optional, List
from game.core.state_manager import GameState
from game.map.map_generator import MapGenerator, MapNode, NodeType
from game.ui.components import Button, Panel
from game.constants import (
    WHITE, BLACK, SCREEN_WIDTH, SCREEN_HEIGHT,
    PANEL_PADDING, BUTTON_HEIGHT, BUTTON_WIDTH,
    STATE_GAME, STATE_MENU, BLUE, RED, GOLD, GREEN,
    PANEL_BG, GRAY
)


class MapState(GameState):
    """Map state for selecting paths and triggering events"""
    
    # Node type colors
    NODE_COLORS = {
        NodeType.BATTLE: (255, 80, 80),      # Red
        NodeType.TREASURE: (255, 215, 0),    # Gold
        NodeType.EVENT: (100, 200, 255),     # Light blue
        NodeType.REST: (100, 255, 100),      # Green
        NodeType.BOSS: (150, 50, 200),       # Purple
    }
    
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.map_generator = MapGenerator(layers=8, branching_factor=2.5)
        self.root_node = None
        self.current_node = None
        self.hovered_node = None
        self.pending_node = None  # Node that was selected but event not completed
        
        # Visual settings
        self.node_radius = 25
        self.layer_spacing = 100
        self.node_spacing = 80
        self.map_offset_x = 100
        self.map_offset_y = 150
        
        # Camera/drag settings
        self.camera_offset_x = 0
        self.camera_offset_y = 0
        self.is_dragging = False
        self.drag_start_pos = None
        self.drag_start_offset = None
        
        # Zoom settings
        self.zoom_scale = 1.0
        self.min_zoom = 0.5
        self.max_zoom = 2.0
        self.zoom_speed = 0.1
        
        # Map bounds (calculated after generation)
        self.map_min_x = 0
        self.map_max_x = 0
        self.map_min_y = 0
        self.map_max_y = 0
        
        # UI components
        self.progress_panel = None
        self.info_panel = None
        self.menu_button = None
        
        self._create_ui()
        self._generate_new_map()
    
    def _create_ui(self):
        """Create UI components"""
        # Progress panel (top)
        self.progress_panel = Panel(
            PANEL_PADDING,
            PANEL_PADDING,
            SCREEN_WIDTH - PANEL_PADDING * 2,
            80,
            PANEL_BG
        )
        
        # Info panel (bottom)
        self.info_panel = Panel(
            PANEL_PADDING,
            SCREEN_HEIGHT - 150,
            SCREEN_WIDTH - PANEL_PADDING * 2,
            130,
            PANEL_BG
        )
        
        # Menu button
        self.menu_button = Button(
            SCREEN_WIDTH - BUTTON_WIDTH - PANEL_PADDING,
            PANEL_PADDING + 90,
            BUTTON_WIDTH,
            BUTTON_HEIGHT,
            "Back to Menu",
            self._on_back_to_menu
        )
    
    def _generate_new_map(self):
        """Generate a new map"""
        self.root_node = self.map_generator.generate()
        self.current_node = None  # No node selected yet
        self.pending_node = None
        # Make only root available at start
        self.root_node.available = True
        self._calculate_node_positions()
        self._calculate_map_bounds()
        # Reset camera and center map
        self.camera_offset_x = 0
        self.camera_offset_y = 0
        self.zoom_scale = 1.0
        self._clamp_camera_offset()  # This will center the map
    
    def _calculate_node_positions(self):
        """Calculate visual positions for all nodes"""
        layers_dict = self.map_generator.layers_dict
        
        for layer_idx, nodes in layers_dict.items():
            num_nodes = len(nodes)
            
            # Calculate Y position (vertical spacing between layers)
            y = self.map_offset_y + layer_idx * self.layer_spacing
            
            # Calculate X positions (spread horizontally)
            total_width = (num_nodes - 1) * self.node_spacing
            start_x = (SCREEN_WIDTH - total_width) // 2
            
            for i, node in enumerate(nodes):
                node.x = start_x + i * self.node_spacing
                node.y = y
    
    def _calculate_map_bounds(self):
        """Calculate the bounding box of the map"""
        if not self.map_generator.nodes:
            return
        
        # Find min/max positions of all nodes
        self.map_min_x = min(node.x for node in self.map_generator.nodes) - self.node_radius * 2
        self.map_max_x = max(node.x for node in self.map_generator.nodes) + self.node_radius * 2
        self.map_min_y = min(node.y for node in self.map_generator.nodes) - self.node_radius * 2
        self.map_max_y = max(node.y for node in self.map_generator.nodes) + self.node_radius * 2
    
    def _clamp_camera_offset(self):
        """Clamp camera offset to keep map visible"""
        # Calculate map dimensions with current zoom
        map_left = self.map_min_x * self.zoom_scale
        map_right = self.map_max_x * self.zoom_scale
        map_top = self.map_min_y * self.zoom_scale
        map_bottom = self.map_max_y * self.zoom_scale
        
        # Calculate boundaries considering UI panels
        ui_top = self.progress_panel.rect.bottom + 20
        ui_bottom = self.info_panel.rect.top - 20
        available_height = ui_bottom - ui_top
        
        # Screen boundaries
        screen_left = 50  # Margin from left edge
        screen_right = SCREEN_WIDTH - 50  # Margin from right edge
        screen_top = ui_top
        screen_bottom = ui_bottom
        
        # Horizontal bounds - ensure map doesn't go too far left or right
        # Map's right edge should not go beyond left screen margin
        min_offset_x = screen_left - map_right
        # Map's left edge should not go beyond right screen margin
        max_offset_x = screen_right - map_left
        
        # Vertical bounds - ensure map doesn't go too far up or down
        # Map's bottom edge should not go beyond top UI area
        min_offset_y = screen_top - map_bottom
        # Map's top edge should not go beyond bottom UI area
        max_offset_y = screen_bottom - map_top
        
        # If map is smaller than viewport, center it instead
        map_width = map_right - map_left
        map_height = map_bottom - map_top
        viewport_width = screen_right - screen_left
        
        if map_width < viewport_width:
            # Center horizontally
            center_offset = (viewport_width - map_width) / 2 + screen_left - map_left
            self.camera_offset_x = center_offset
        else:
            # Clamp to bounds
            self.camera_offset_x = max(min_offset_x, min(max_offset_x, self.camera_offset_x))
        
        if map_height < available_height:
            # Center vertically
            center_offset = (available_height - map_height) / 2 + screen_top - map_top
            self.camera_offset_y = center_offset
        else:
            # Clamp to bounds
            self.camera_offset_y = max(min_offset_y, min(max_offset_y, self.camera_offset_y))
    
    def _on_back_to_menu(self):
        """Back to menu callback"""
        self.state_manager.change_state(STATE_MENU)
    
    def on_enter(self):
        """Called when entering map state"""
        print("Entered map state")
        
        # If returning from battle, mark pending node as completed
        if self.pending_node:
            print(f"Marking node {self.pending_node.id} as completed")
            self.map_generator.mark_node_visited(self.pending_node)
            self.current_node = self.pending_node
            self.pending_node = None
            
            # Update available nodes to only show children of current node
            self._update_available_nodes()
        
        # Only generate new map if no map exists
        if not self.root_node:
            self._generate_new_map()
    
    def _update_available_nodes(self):
        """Update which nodes are available based on current position"""
        # Clear all available flags
        for node in self.map_generator.nodes:
            node.available = False
        
        # Make current node's children available
        if self.current_node:
            for child in self.current_node.children:
                if not child.visited:
                    child.available = True
    
    def on_exit(self):
        """Called when exiting map state"""
        print("Exited map state")
    
    def handle_event(self, event):
        """Handle input events"""
        self.menu_button.handle_event(event)
        
        # Mouse button down - start dragging or click node
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                clicked_node = self._get_node_at_pos(event.pos)
                
                if clicked_node and clicked_node.available and self._is_node_reachable(clicked_node):
                    # Click on available node
                    self._select_node(clicked_node)
                else:
                    # Start dragging map
                    self.is_dragging = True
                    self.drag_start_pos = event.pos
                    self.drag_start_offset = (self.camera_offset_x, self.camera_offset_y)
            
            elif event.button == 3:  # Right click - always allows dragging
                self.is_dragging = True
                self.drag_start_pos = event.pos
                self.drag_start_offset = (self.camera_offset_x, self.camera_offset_y)
        
        # Mouse button up - stop dragging
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in (1, 3):
                self.is_dragging = False
                self.drag_start_pos = None
                self.drag_start_offset = None
        
        # Mouse motion - drag map or highlight nodes
        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging and self.drag_start_pos:
                # Update camera offset based on drag
                dx = event.pos[0] - self.drag_start_pos[0]
                dy = event.pos[1] - self.drag_start_pos[1]
                self.camera_offset_x = self.drag_start_offset[0] + dx
                self.camera_offset_y = self.drag_start_offset[1] + dy
                # Clamp to bounds
                self._clamp_camera_offset()
            else:
                # Highlight nodes on hover
                self.hovered_node = self._get_node_at_pos(event.pos)
        
        # Mouse wheel - zoom
        elif event.type == pygame.MOUSEWHEEL:
            # Store mouse position before zoom for zoom-to-cursor effect
            mouse_pos = pygame.mouse.get_pos()
            
            # Calculate world position at mouse cursor before zoom
            # world_pos = (screen_pos - camera_offset) / zoom
            world_x_before = (mouse_pos[0] - self.camera_offset_x) / self.zoom_scale
            world_y_before = (mouse_pos[1] - self.camera_offset_y) / self.zoom_scale
            
            # Update zoom
            old_zoom = self.zoom_scale
            if event.y > 0:  # Scroll up - zoom in
                self.zoom_scale = min(self.max_zoom, self.zoom_scale + self.zoom_speed)
            elif event.y < 0:  # Scroll down - zoom out
                self.zoom_scale = max(self.min_zoom, self.zoom_scale - self.zoom_speed)
            
            # Adjust camera offset to keep the same world position under cursor
            # screen_pos = world_pos * zoom + camera_offset
            # camera_offset = screen_pos - world_pos * zoom
            if self.zoom_scale != old_zoom:
                self.camera_offset_x = mouse_pos[0] - world_x_before * self.zoom_scale
                self.camera_offset_y = mouse_pos[1] - world_y_before * self.zoom_scale
                
                # Clamp to bounds
                self._clamp_camera_offset()
        
        # Keyboard shortcuts
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_g:
                # Generate new map (for testing)
                self._generate_new_map()
            elif event.key == pygame.K_r:
                # Reset camera position and zoom, then center map
                self.camera_offset_x = 0
                self.camera_offset_y = 0
                self.zoom_scale = 1.0
                self._clamp_camera_offset()  # This will center the map
    
    def _get_node_at_pos(self, pos) -> Optional[MapNode]:
        """Get node at mouse position"""
        mx, my = pos
        
        for node in self.map_generator.nodes:
            # Apply camera offset and zoom to node position
            node_screen_x = node.x * self.zoom_scale + self.camera_offset_x
            node_screen_y = node.y * self.zoom_scale + self.camera_offset_y
            
            dx = node_screen_x - mx
            dy = node_screen_y - my
            distance = math.sqrt(dx * dx + dy * dy)
            
            # Scale node radius with zoom
            scaled_radius = self.node_radius * self.zoom_scale
            
            if distance <= scaled_radius:
                return node
        
        return None
    
    def _is_node_reachable(self, node: MapNode) -> bool:
        """Check if node is reachable from current node"""
        if not self.current_node:
            # At start, only root node is reachable
            return node == self.root_node
        
        # Check if node is a direct child of current node
        return node in self.current_node.children
    
    def _select_node(self, node: MapNode):
        """Select a node and trigger its event"""
        print(f"Selected node: {node}")
        
        # Store as pending node (will be marked visited when returning from event)
        self.pending_node = node
        
        # Trigger event based on node type
        self._trigger_event(node)
    
    def _trigger_event(self, node: MapNode):
        """Trigger event for selected node"""
        if node.type == NodeType.BATTLE:
            print(f"⚔️ Battle triggered at node {node.id}!")
            # Transition to battle state (node will be marked complete on return)
            self.state_manager.change_state(STATE_GAME)
        elif node.type == NodeType.TREASURE:
            print(f"💰 Treasure found at node {node.id}! +100 Gold")
            # Immediate completion for non-battle nodes
            self.map_generator.mark_node_visited(node)
            self.current_node = node
            self.pending_node = None
            self._update_available_nodes()
        elif node.type == NodeType.EVENT:
            events = [
                "You found a mysterious potion!",
                "A traveling merchant offers his wares.",
                "You encounter a strange shrine...",
                "A fairy grants you a blessing!",
            ]
            import random
            event_text = random.choice(events)
            print(f"❓ Random event at node {node.id}: {event_text}")
            # Immediate completion for non-battle nodes
            self.map_generator.mark_node_visited(node)
            self.current_node = node
            self.pending_node = None
            self._update_available_nodes()
        elif node.type == NodeType.REST:
            print(f"🛌 Rest area at node {node.id}. HP fully restored!")
            # Immediate completion for non-battle nodes
            self.map_generator.mark_node_visited(node)
            self.current_node = node
            self.pending_node = None
            self._update_available_nodes()
        elif node.type == NodeType.BOSS:
            print(f"👹 Boss battle at node {node.id}!")
            # Transition to boss battle (node will be marked complete on return)
            self.state_manager.change_state(STATE_GAME)
    
    def update(self, dt):
        """Update game logic"""
        pass
    
    def render(self, screen):
        """Render map"""
        screen.fill(BLACK)
        
        # Render connections (lines between nodes)
        self._render_connections(screen)
        
        # Render nodes
        self._render_nodes(screen)
        
        # Render UI panels
        self._render_progress_panel(screen)
        self._render_info_panel(screen)
        
        # Render buttons
        self.menu_button.render(screen)
    
    def _render_connections(self, screen):
        """Render lines connecting nodes"""
        for node in self.map_generator.nodes:
            for child in node.children:
                # Determine line color based on visited status
                if node.visited and child.visited:
                    color = GREEN
                    width = 3
                elif node.visited:
                    color = WHITE
                    width = 2
                else:
                    color = GRAY
                    width = 1
                
                # Apply camera offset and zoom
                start_pos = (
                    node.x * self.zoom_scale + self.camera_offset_x,
                    node.y * self.zoom_scale + self.camera_offset_y
                )
                end_pos = (
                    child.x * self.zoom_scale + self.camera_offset_x,
                    child.y * self.zoom_scale + self.camera_offset_y
                )
                
                # Scale line width with zoom
                scaled_width = max(1, int(width * self.zoom_scale))
                
                pygame.draw.line(
                    screen,
                    color,
                    start_pos,
                    end_pos,
                    scaled_width
                )
    
    def _render_nodes(self, screen):
        """Render all map nodes"""
        for node in self.map_generator.nodes:
            # Apply camera offset and zoom
            screen_x = int(node.x * self.zoom_scale + self.camera_offset_x)
            screen_y = int(node.y * self.zoom_scale + self.camera_offset_y)
            
            # Determine node color
            base_color = self.NODE_COLORS.get(node.type, WHITE)
            
            # Adjust color based on state
            if node.visited:
                # Darken visited nodes
                color = tuple(c // 2 for c in base_color)
            elif node.available:
                # Brighten available nodes
                color = base_color
            else:
                # Gray out unavailable nodes
                color = GRAY
            
            # Scale node radius with zoom
            scaled_radius = int(self.node_radius * self.zoom_scale)
            
            # Draw node circle
            pygame.draw.circle(screen, color, (screen_x, screen_y), scaled_radius)
            
            # Draw border
            border_color = WHITE
            border_width = 2
            
            if node == self.current_node:
                border_color = GOLD
                border_width = 4
            elif node == self.hovered_node and node.available:
                border_color = WHITE
                border_width = 3
            
            # Scale border width with zoom
            scaled_border = max(1, int(border_width * self.zoom_scale))
            
            pygame.draw.circle(screen, border_color, (screen_x, screen_y), scaled_radius, scaled_border)
            
            # Draw icon/symbol for node type
            self._render_node_icon(screen, node, screen_x, screen_y)
    
    def _render_node_icon(self, screen, node: MapNode, screen_x: int, screen_y: int):
        """Render icon/text on node"""
        # Scale font size with zoom
        font_size = max(12, int(24 * self.zoom_scale))
        font = pygame.font.Font(None, font_size)
        
        # Choose symbol based on type
        symbols = {
            NodeType.BATTLE: "⚔",
            NodeType.TREASURE: "💰",
            NodeType.EVENT: "?",
            NodeType.REST: "🛌",
            NodeType.BOSS: "👹",
        }
        
        # Fallback to letter if symbol not available
        text_map = {
            NodeType.BATTLE: "B",
            NodeType.TREASURE: "T",
            NodeType.EVENT: "E",
            NodeType.REST: "R",
            NodeType.BOSS: "X",
        }
        
        symbol = text_map.get(node.type, "?")
        text = font.render(symbol, True, WHITE)
        text_rect = text.get_rect(center=(screen_x, screen_y))
        screen.blit(text, text_rect)
    
    def _render_progress_panel(self, screen):
        """Render progress information"""
        self.progress_panel.render(screen)
        
        padding = 20
        x = self.progress_panel.rect.x + padding
        y = self.progress_panel.rect.y + padding
        
        font_title = pygame.font.Font(None, 36)
        font_text = pygame.font.Font(None, 24)
        
        # Title
        title = font_title.render("MAP PROGRESS", True, GOLD)
        screen.blit(title, (x, y))
        
        # Progress info
        current_layer = self.current_node.layer if self.current_node else 0
        total_layers = self.map_generator.layers
        
        progress_text = f"Layer {current_layer + 1} / {total_layers}"
        text = font_text.render(progress_text, True, WHITE)
        screen.blit(text, (x + 250, y + 8))
        
        # Nodes visited
        visited_count = sum(1 for node in self.map_generator.nodes if node.visited)
        total_nodes = len(self.map_generator.nodes)
        nodes_text = f"Nodes: {visited_count} / {total_nodes}"
        text = font_text.render(nodes_text, True, WHITE)
        screen.blit(text, (x + 500, y + 8))
    
    def _render_info_panel(self, screen):
        """Render node information"""
        self.info_panel.render(screen)
        
        padding = 20
        x = self.info_panel.rect.x + padding
        y = self.info_panel.rect.y + padding
        
        font_title = pygame.font.Font(None, 28)
        font_text = pygame.font.Font(None, 22)
        
        # Show info for hovered or current node
        display_node = self.hovered_node if self.hovered_node else self.current_node
        
        if display_node:
            # Node type
            type_name = display_node.type.value.upper()
            color = self.NODE_COLORS.get(display_node.type, WHITE)
            title = font_title.render(f"{type_name} NODE", True, color)
            screen.blit(title, (x, y))
            
            # Status
            if display_node.visited:
                status = "COMPLETED"
                status_color = GREEN
            elif display_node.available:
                status = "AVAILABLE"
                status_color = GOLD
            else:
                status = "LOCKED"
                status_color = GRAY
            
            status_text = font_text.render(f"Status: {status}", True, status_color)
            screen.blit(status_text, (x, y + 35))
            
            # Description
            descriptions = {
                NodeType.BATTLE: "Fight enemies to gain experience and loot",
                NodeType.TREASURE: "Open a treasure chest for rewards",
                NodeType.EVENT: "Encounter a random event",
                NodeType.REST: "Rest to restore HP and prepare for battles",
                NodeType.BOSS: "Face a powerful boss enemy",
            }
            
            desc = descriptions.get(display_node.type, "Unknown node type")
            desc_text = font_text.render(desc, True, WHITE)
            screen.blit(desc_text, (x, y + 65))
            
            # Show zoom level
            zoom_text = f"Zoom: {int(self.zoom_scale * 100)}%"
            zoom_render = font_text.render(zoom_text, True, GRAY)
            screen.blit(zoom_render, (x, y + 95))
        else:
            # Instructions
            title = font_title.render("SELECT A PATH", True, GOLD)
            screen.blit(title, (x, y))
            
            inst = "Click on an available node to progress through the map"
            inst_text = font_text.render(inst, True, WHITE)
            screen.blit(inst_text, (x, y + 35))
            
            # Drag and zoom instructions
            drag_inst = "Left/Right-click & drag to move | Scroll to zoom | Press R to reset"
            drag_text = font_text.render(drag_inst, True, GRAY)
            screen.blit(drag_text, (x, y + 65))
            
            # Show zoom level
            zoom_text = f"Zoom: {int(self.zoom_scale * 100)}%"
            zoom_render = font_text.render(zoom_text, True, GRAY)
            screen.blit(zoom_render, (x, y + 95))
