"""
Game state - Main gameplay screen with combat system
"""

import pygame
from game.core.state_manager import GameState
from game.core.turn_system import TurnSystem
from game.ui.components import Button, HeroPanel, TurnPanel, UnitInfoPanel, CombatLogPanel
from game.constants import (
    WHITE, BLACK, SCREEN_WIDTH, SCREEN_HEIGHT,
    PANEL_WIDTH, PANEL_PADDING, BUTTON_WIDTH, BUTTON_HEIGHT,
    STATE_GAME_OVER, TURN_AI, TURN_PLAYER
)
from game.combat.hex_grid import HexGrid, HexCell
from game.combat.combat_manager import CombatManager
from game.combat.ai import SimpleAI
from game.entities.unit import create_warrior, create_archer, create_knight, UnitType


class GamePlayState(GameState):
    """Main gameplay state with combat"""
    
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.turn_system = TurnSystem()
        self.turn_system.register_listener(self)
        
        # Combat system
        self.hex_grid = None
        self.combat_manager = None
        self.ai = None
        
        # UI components
        self.hero_panel = None
        self.turn_panel = None
        self.unit_info_panel = None
        self.combat_log_panel = None
        self.end_turn_button = None
        self.quick_win_button = None
        self.auto_battle_button = None
        self.menu_button = None
        
        # Interaction state
        self.hovered_cell = None
        self.show_movement_range = False
        self.show_attack_range = False
        
        # AI timer
        self.ai_turn_timer = 0
        self.ai_turn_delay = 1.0  # seconds
        
        self._create_ui()
        self._setup_combat()
    
    def _create_ui(self):
        """Create UI components"""
        # Hero panel (left side)
        self.hero_panel = HeroPanel(
            PANEL_PADDING,
            PANEL_PADDING,
            PANEL_WIDTH,
            250
        )
        
        # Turn panel (top center)
        turn_panel_width = 300
        self.turn_panel = TurnPanel(
            (SCREEN_WIDTH - turn_panel_width) // 2,
            PANEL_PADDING,
            turn_panel_width,
            150
        )
        
        # Unit info panel (right side)
        self.unit_info_panel = UnitInfoPanel(
            SCREEN_WIDTH - PANEL_WIDTH - PANEL_PADDING,
            PANEL_PADDING,
            PANEL_WIDTH,
            400
        )
        
        # Combat log panel (bottom left)
        combat_log_height = 180
        self.combat_log_panel = CombatLogPanel(
            PANEL_PADDING,
            SCREEN_HEIGHT - combat_log_height - PANEL_PADDING,
            PANEL_WIDTH + 150,
            combat_log_height
        )
        
        # End turn button (bottom right)
        self.end_turn_button = Button(
            SCREEN_WIDTH - PANEL_WIDTH - PANEL_PADDING,
            SCREEN_HEIGHT - PANEL_PADDING - BUTTON_HEIGHT,
            PANEL_WIDTH,
            BUTTON_HEIGHT,
            "End Turn",
            self._on_end_turn
        )
        
        # Quick win button (bottom right, above end turn) - for testing
        self.quick_win_button = Button(
            SCREEN_WIDTH - PANEL_WIDTH - PANEL_PADDING,
            SCREEN_HEIGHT - PANEL_PADDING - BUTTON_HEIGHT * 3 - 20,
            PANEL_WIDTH,
            BUTTON_HEIGHT,
            "Quick Win (Test)",
            self._on_quick_win
        )
        
        # Auto battle button (bottom right, above quick win)
        self.auto_battle_button = Button(
            SCREEN_WIDTH - PANEL_WIDTH - PANEL_PADDING,
            SCREEN_HEIGHT - PANEL_PADDING - BUTTON_HEIGHT * 2 - 10,
            PANEL_WIDTH,
            BUTTON_HEIGHT,
            "Auto Battle",
            self._on_auto_battle
        )
        
        # Menu button (top right, below unit info)
        self.menu_button = Button(
            SCREEN_WIDTH - PANEL_WIDTH - PANEL_PADDING,
            PANEL_PADDING + 410,
            PANEL_WIDTH,
            BUTTON_HEIGHT,
            "Back to Menu",
            self._on_back_to_menu
        )
    
    def _setup_combat(self):
        """Setup combat system"""
        # Calculate game area
        game_area_x = PANEL_WIDTH + PANEL_PADDING * 2
        game_area_y = PANEL_PADDING + BUTTON_HEIGHT + 20
        game_area_width = SCREEN_WIDTH - PANEL_WIDTH * 2 - PANEL_PADDING * 4
        game_area_height = SCREEN_HEIGHT - PANEL_PADDING * 2 - BUTTON_HEIGHT - 20
        
        # Create hex grid
        hex_size = 30
        grid_width = 10
        grid_height = 8
        
        # Center the grid in game area
        grid_pixel_width = grid_width * hex_size * 1.73 * 1.5
        grid_pixel_height = grid_height * hex_size * 1.5
        offset_x = game_area_x + (game_area_width - grid_pixel_width) // 2 + 100
        offset_y = game_area_y + (game_area_height - grid_pixel_height) // 2 + 80
        
        self.hex_grid = HexGrid(grid_width, grid_height, hex_size, offset_x, offset_y)
        self.combat_manager = CombatManager(self.hex_grid)
        self.ai = SimpleAI(self.combat_manager)
        
        # Add initial units
        self._spawn_units()
    
    def _spawn_units(self):
        """Spawn initial units on the battlefield"""
        # Player units (left side)
        player_units = [
            (create_warrior(UnitType.PLAYER), HexCell(0, 2)),
            (create_archer(UnitType.PLAYER), HexCell(1, 3)),
            (create_knight(UnitType.PLAYER), HexCell(0, 4)),
        ]
        
        for unit, cell in player_units:
            self.combat_manager.add_unit(unit, cell)
        
        # Enemy units (right side)
        enemy_units = [
            (create_warrior(UnitType.ENEMY), HexCell(8, 2)),
            (create_archer(UnitType.ENEMY), HexCell(7, 3)),
            (create_knight(UnitType.ENEMY), HexCell(8, 4)),
        ]
        
        for unit, cell in enemy_units:
            self.combat_manager.add_unit(unit, cell)
    
    def _on_end_turn(self):
        """End turn callback"""
        if self.turn_system.is_player_turn():
            # Reset player units
            self.combat_manager.reset_player_units_turn()
            self.combat_manager.deselect_unit()
            self.unit_info_panel.clear()
            
            self.turn_system.next_turn()
            self.ai_turn_timer = 0
    
    def _on_quick_win(self):
        """Quick win for testing - kill all enemy units"""
        print("Quick Win activated!")
        # Kill all enemy units
        for unit in self.combat_manager.units[:]:  # Use slice to avoid modifying list during iteration
            if unit.unit_type == UnitType.ENEMY:
                unit.hp = 0
        
        # Check battle status
        self._check_battle_over()
    
    def _on_auto_battle(self):
        """Auto-battle simulation - calculate winner based on stats"""
        print("Auto Battle simulation starting...")
        
        # Calculate total power for each side
        player_power = 0
        enemy_power = 0
        
        for unit in self.combat_manager.units:
            # Power calculation: HP + (ATK * 2) + DEF
            unit_power = unit.hp + (unit.attack * 2) + unit.defense
            
            if unit.unit_type == UnitType.PLAYER:
                player_power += unit_power
            else:
                enemy_power += unit_power
        
        print(f"Player power: {player_power}, Enemy power: {enemy_power}")
        
        # Add some randomness (±20%)
        import random
        player_power_final = int(player_power * random.uniform(0.8, 1.2))
        enemy_power_final = int(enemy_power * random.uniform(0.8, 1.2))
        
        print(f"Final power (with randomness): Player={player_power_final}, Enemy={enemy_power_final}")
        
        # Determine winner and apply damage
        if player_power_final > enemy_power_final:
            # Player wins - kill all enemies, damage player units proportionally
            print("✓ Player wins auto-battle!")
            power_ratio = enemy_power_final / player_power_final
            
            for unit in self.combat_manager.units[:]:
                if unit.unit_type == UnitType.ENEMY:
                    unit.hp = 0
                else:
                    # Reduce player HP based on enemy power
                    damage = int(unit.max_hp * power_ratio * 0.3)  # Take up to 30% damage
                    unit.hp = max(1, unit.hp - damage)
        else:
            # Enemy wins - player loses
            print("✗ Enemy wins auto-battle!")
            for unit in self.combat_manager.units[:]:
                if unit.unit_type == UnitType.PLAYER:
                    unit.hp = 0
        
        # Check battle status and transition
        self._check_battle_over()
    
    def _on_back_to_menu(self):
        """Back to menu callback"""
        from game.constants import STATE_MENU
        self.state_manager.change_state(STATE_MENU)
    
    def on_turn_changed(self, turn_type, turn_number):
        """Callback when turn changes"""
        self.turn_panel.update_turn(self.turn_system.get_turn_info())
        print(f"Turn changed to: {turn_type}, Turn #{turn_number}")
        
        if turn_type == TURN_AI:
            # Reset enemy units at start of AI turn
            self.combat_manager.reset_enemy_units_turn()
    
    def on_enter(self):
        """Called when entering game state"""
        print("Entered game state")
        self.turn_system.reset()
        self.ai_turn_timer = 0
        self.turn_panel.update_turn(self.turn_system.get_turn_info())
        
        # Reset combat
        self._setup_combat()
    
    def on_exit(self):
        """Called when exiting game state"""
        print("Exited game state")
    
    def handle_event(self, event):
        """Handle input events"""
        # Handle UI buttons
        self.end_turn_button.handle_event(event)
        self.quick_win_button.handle_event(event)
        self.auto_battle_button.handle_event(event)
        self.menu_button.handle_event(event)
        
        # Only handle game events during player turn
        if not self.turn_system.is_player_turn():
            return
        
        # Mouse motion - highlight hex
        if event.type == pygame.MOUSEMOTION:
            self.hovered_cell = self.hex_grid.pixel_to_hex(event.pos[0], event.pos[1])
        
        # Right click - view enemy unit info or deselect
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:  # Right click
            clicked_cell = self.hex_grid.pixel_to_hex(event.pos[0], event.pos[1])
            
            if self.hex_grid.is_valid_cell(clicked_cell):
                clicked_unit = self.combat_manager.get_unit_at(clicked_cell)
                
                # If right-clicking on enemy, show info without selecting
                if clicked_unit and clicked_unit.unit_type == UnitType.ENEMY:
                    self.unit_info_panel.update_unit(clicked_unit)
                else:
                    # Otherwise deselect
                    self.combat_manager.deselect_unit()
                    self.unit_info_panel.clear()
            else:
                self.combat_manager.deselect_unit()
                self.unit_info_panel.clear()
        
        # Mouse click - select unit or move/attack
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Left click
            clicked_cell = self.hex_grid.pixel_to_hex(event.pos[0], event.pos[1])
            
            if not self.hex_grid.is_valid_cell(clicked_cell):
                return
            
            selected = self.combat_manager.selected_unit
            clicked_unit = self.combat_manager.get_unit_at(clicked_cell)
            
            if selected is None:
                # No unit selected, try to select one
                if clicked_unit and clicked_unit.unit_type == UnitType.PLAYER:
                    self.combat_manager.select_unit(clicked_cell)
                    self.unit_info_panel.update_unit(clicked_unit)
                elif clicked_unit and clicked_unit.unit_type == UnitType.ENEMY:
                    # Shift+Click on enemy to view info without selecting
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                        self.unit_info_panel.update_unit(clicked_unit)
            else:
                # Unit is selected
                if clicked_unit == selected:
                    # Clicked same unit, deselect
                    self.combat_manager.deselect_unit()
                    self.unit_info_panel.clear()
                elif clicked_unit and clicked_unit.unit_type == UnitType.PLAYER:
                    # Clicked another player unit, select it
                    self.combat_manager.select_unit(clicked_cell)
                    self.unit_info_panel.update_unit(clicked_unit)
                elif clicked_unit and clicked_unit.unit_type == UnitType.ENEMY:
                    # Clicked enemy, try to attack
                    if self.combat_manager.can_attack(selected, clicked_cell):
                        result = self.combat_manager.execute_attack(selected, clicked_cell)
                        if result and result.defender_killed:
                            self._check_battle_over()
                        # Update unit info after attack
                        self.unit_info_panel.update_unit(selected)
                else:
                    # Clicked empty cell, try to move
                    if self.combat_manager.can_move_to(selected, clicked_cell):
                        self.combat_manager.move_unit(selected, clicked_cell)
                        # Update unit info after move
                        self.unit_info_panel.update_unit(selected)
        
        # Keyboard shortcuts
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self._on_end_turn()
            elif event.key == pygame.K_ESCAPE:
                self.combat_manager.deselect_unit()
                self.unit_info_panel.clear()
    
    def update(self, dt):
        """Update game logic"""
        # Update combat log panel
        recent_messages = self.combat_manager.get_recent_log(6)
        self.combat_log_panel.update_messages(recent_messages)
        
        # AI turn
        if self.turn_system.is_ai_turn():
            self.ai_turn_timer += dt
            if self.ai_turn_timer >= self.ai_turn_delay:
                print("AI executing turn...")
                self.ai.execute_turn()
                self._check_battle_over()
                
                print("AI turn completed")
                self.turn_system.next_turn()
                self.ai_turn_timer = 0
    
    def _check_battle_over(self):
        """Check if battle is over"""
        is_over, winner = self.combat_manager.is_battle_over()
        if is_over:
            print(f"Battle over! Winner: {winner}")
            if winner == "player":
                # Victory - return to map
                from game.constants import STATE_MAP
                print("Victory! Returning to map...")
                # Add a small delay before transition
                import time
                time.sleep(1)
                self.state_manager.change_state(STATE_MAP)
            else:
                # Defeat - game over
                print("Defeat! Game Over")
                # TODO: Transition to game over state
    
    def render(self, screen):
        """Render game"""
        screen.fill(BLACK)
        
        # Render combat area first (background)
        self._render_combat(screen)
        
        # Render UI panels on top
        self.hero_panel.render(screen)
        self.turn_panel.render(screen)
        self.unit_info_panel.render(screen)
        self.combat_log_panel.render(screen)
        
        # Render buttons
        if self.turn_system.is_player_turn():
            self.end_turn_button.render(screen)
        self.quick_win_button.render(screen)  # Always visible for testing
        self.auto_battle_button.render(screen)  # Always visible
        self.menu_button.render(screen)
    
    def _render_combat(self, screen):
        """Render the combat grid and units"""
        # Highlight ranges for selected unit
        selected = self.combat_manager.selected_unit
        highlighted_cells = []
        
        if selected and self.turn_system.is_player_turn():
            # Show movement range
            if selected.can_move():
                movement_range = self.combat_manager.get_movement_range(selected)
                for cell in movement_range:
                    highlighted_cells.append((cell, (100, 255, 100, 80)))  # Green
            
            # Show attack range
            if selected.can_attack():
                attack_range = self.combat_manager.get_attack_range(selected)
                for cell in attack_range:
                    # Check if there's an enemy here
                    unit = self.combat_manager.get_unit_at(cell)
                    if unit and unit.unit_type == UnitType.ENEMY:
                        highlighted_cells.append((cell, (255, 100, 100, 120)))  # Red
                    else:
                        highlighted_cells.append((cell, (255, 255, 100, 80)))  # Yellow
        
        # Highlight hovered cell
        if self.hovered_cell and self.hex_grid.is_valid_cell(self.hovered_cell):
            highlighted_cells.append((self.hovered_cell, (200, 200, 255, 60)))  # Light blue
        
        # Render grid
        self.hex_grid.render(screen)
        
        # Render highlights
        for cell, color in highlighted_cells:
            self.hex_grid.render_cell(screen, cell, color[:3], color[3])
        
        # Render units
        for unit in self.combat_manager.units:
            is_selected = (unit == selected)
            unit.render(screen, self.hex_grid, is_selected)
