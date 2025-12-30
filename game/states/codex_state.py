"""
Codex State - Visual browser for game data integrated into the game
"""

import pygame
from game.core.state_manager import GameState
from game.constants import (
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, BLUE, GREEN, RED, 
    GOLD, SCREEN_WIDTH, SCREEN_HEIGHT, STATE_MENU
)
from game.data import get_data_loader


class CodexState(GameState):
    """Codex/Encyclopedia state for browsing game data"""
    
    def __init__(self, state_manager):
        super().__init__(state_manager)
        
        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.header_font = pygame.font.Font(None, 32)
        self.text_font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 20)
        
        # Colors
        self.purple = (200, 100, 255)
        self.orange = (255, 165, 0)
        
        # Data categories
        self.categories = ['Heroes', 'Units', 'Spells', 'Specialties', 'Talents', 'Items']
        self.current_category = 0
        self.scroll_offset = 0
        self.selected_item = None
        
        # Load data loader
        self.loader = get_data_loader()
        
        # Sidebar dimensions
        self.sidebar_width = 200
        
        # List dimensions
        self.list_x = self.sidebar_width + 20
        self.list_width = 350
        self.list_item_height = 70
        
        # Detail dimensions
        self.detail_x = self.list_x + self.list_width + 20
        self.detail_width = SCREEN_WIDTH - self.detail_x - 20
    
    def get_category_data(self, category: str):
        """Get all data for a category"""
        category_map = {
            'Heroes': 'heroes',
            'Units': 'units',
            'Spells': 'spells',
            'Specialties': 'specialties',
            'Talents': 'talents',
            'Items': 'items'
        }
        return self.loader.get_all(category_map[category])
    
    def on_enter(self):
        """Called when entering codex state"""
        print("Entered codex state")
        self.current_category = 0
        self.scroll_offset = 0
        self.selected_item = None
    
    def on_exit(self):
        """Called when exiting codex state"""
        print("Exited codex state")
    
    def handle_event(self, event):
        """Handle input events"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                self._handle_click(event.pos)
            elif event.button == 4:  # Scroll up
                self.scroll_offset = max(0, self.scroll_offset - 50)
            elif event.button == 5:  # Scroll down
                self.scroll_offset += 50
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # Return to menu
                self.state_manager.change_state(STATE_MENU)
            elif event.key == pygame.K_UP:
                self.scroll_offset = max(0, self.scroll_offset - 50)
            elif event.key == pygame.K_DOWN:
                self.scroll_offset += 50
    
    def _handle_click(self, pos):
        """Handle mouse click"""
        x, y = pos
        
        # Check sidebar clicks
        if x < self.sidebar_width:
            # Category buttons
            button_y = 80
            for i in range(len(self.categories)):
                if button_y <= y <= button_y + 40:
                    self.current_category = i
                    self.scroll_offset = 0
                    self.selected_item = None
                    return
                button_y += 50
        
        # Check list clicks
        elif x < self.list_x + self.list_width:
            items = self.get_category_data(self.categories[self.current_category])
            list_y = 100 - self.scroll_offset
            
            for item in items:
                if list_y <= y <= list_y + self.list_item_height and list_y >= 100:
                    self.selected_item = item
                    return
                list_y += self.list_item_height + 10
        
        # Check back button
        back_button_rect = pygame.Rect(20, SCREEN_HEIGHT - 70, 150, 50)
        if back_button_rect.collidepoint(pos):
            self.state_manager.change_state(STATE_MENU)
    
    def update(self, dt):
        """Update codex logic"""
        pass
    
    def render(self, screen):
        """Render codex"""
        screen.fill(BLACK)
        
        self._draw_sidebar(screen)
        self._draw_item_list(screen)
        self._draw_detail_panel(screen)
        self._draw_back_button(screen)
        
        # Instructions at bottom
        inst_text = self.small_font.render(
            "Click categories/items to browse | Scroll with mouse wheel | ESC to return", 
            True, GRAY
        )
        inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20))
        screen.blit(inst_text, inst_rect)
    
    def _draw_sidebar(self, screen):
        """Draw category sidebar"""
        pygame.draw.rect(screen, DARK_GRAY, (0, 0, self.sidebar_width, SCREEN_HEIGHT))
        
        # Title
        title = self.header_font.render("Codex", True, GOLD)
        screen.blit(title, (20, 20))
        
        # Category buttons
        y = 80
        for i, category in enumerate(self.categories):
            color = BLUE if i == self.current_category else GRAY
            pygame.draw.rect(screen, color, (10, y, self.sidebar_width - 20, 40))
            pygame.draw.rect(screen, WHITE, (10, y, self.sidebar_width - 20, 40), 2)
            
            text = self.text_font.render(category, True, WHITE)
            text_rect = text.get_rect(center=(self.sidebar_width // 2, y + 20))
            screen.blit(text, text_rect)
            
            y += 50
        
        # Stats at bottom
        stats = self.loader.get_stats()
        y = SCREEN_HEIGHT - 200
        stats_title = self.small_font.render("Data Stats:", True, WHITE)
        screen.blit(stats_title, (20, y))
        y += 25
        
        for data_type, count in stats.items():
            stat_text = self.small_font.render(f"{data_type}: {count}", True, LIGHT_GRAY)
            screen.blit(stat_text, (20, y))
            y += 20
    
    def _draw_item_list(self, screen):
        """Draw list of items in current category"""
        # Background
        list_bg = pygame.Rect(self.list_x, 0, self.list_width, SCREEN_HEIGHT)
        pygame.draw.rect(screen, (20, 20, 30), list_bg)
        
        # Title
        category = self.categories[self.current_category]
        title = self.header_font.render(category, True, WHITE)
        screen.blit(title, (self.list_x + 20, 30))
        
        # Items
        items = self.get_category_data(category)
        y = 100 - self.scroll_offset
        
        # Create clipping rect for scrolling
        clip_rect = pygame.Rect(self.list_x, 100, self.list_width, SCREEN_HEIGHT - 100)
        screen.set_clip(clip_rect)
        
        for item in items:
            if y >= 80 and y < SCREEN_HEIGHT:
                is_selected = (item == self.selected_item)
                self._draw_list_item(screen, item, self.list_x + 10, y, is_selected)
            y += self.list_item_height + 10
        
        screen.set_clip(None)
        
        # Scroll indicator
        if len(items) * (self.list_item_height + 10) > SCREEN_HEIGHT - 100:
            scroll_text = self.small_font.render("↓ Scroll for more ↓", True, GRAY)
            text_rect = scroll_text.get_rect(center=(self.list_x + self.list_width // 2, SCREEN_HEIGHT - 30))
            screen.blit(scroll_text, text_rect)
    
    def _draw_list_item(self, screen, item, x, y, is_selected):
        """Draw a single list item"""
        bg_color = (50, 100, 150) if is_selected else (40, 40, 50)
        pygame.draw.rect(screen, bg_color, (x, y, self.list_width - 20, self.list_item_height))
        pygame.draw.rect(screen, WHITE if is_selected else GRAY, 
                        (x, y, self.list_width - 20, self.list_item_height), 2)
        
        # Name
        name = item.get('name', item.get('id', 'Unknown'))
        name_text = self.text_font.render(name, True, WHITE)
        screen.blit(name_text, (x + 10, y + 5))
        
        # ID
        item_id = item.get('id', '')
        id_text = self.small_font.render(f"ID: {item_id}", True, LIGHT_GRAY)
        screen.blit(id_text, (x + 10, y + 30))
    
    def _draw_detail_panel(self, screen):
        """Draw detailed view of selected item"""
        if not self.selected_item:
            # Show instructions
            detail_bg = pygame.Rect(self.detail_x, 0, self.detail_width, SCREEN_HEIGHT)
            pygame.draw.rect(screen, (30, 30, 40), detail_bg)
            
            msg = self.header_font.render("Select an item to view details", True, GRAY)
            msg_rect = msg.get_rect(center=(self.detail_x + self.detail_width // 2, SCREEN_HEIGHT // 2))
            screen.blit(msg, msg_rect)
            return
        
        # Background
        detail_bg = pygame.Rect(self.detail_x, 0, self.detail_width, SCREEN_HEIGHT)
        pygame.draw.rect(screen, (30, 30, 40), detail_bg)
        pygame.draw.rect(screen, GOLD, (self.detail_x, 0, self.detail_width, SCREEN_HEIGHT), 3)
        
        # Name
        name = self.selected_item.get('name', 'Unknown')
        name_text = self.header_font.render(name, True, GOLD)
        screen.blit(name_text, (self.detail_x + 20, 30))
        
        # ID
        item_id = self.selected_item.get('id', '')
        id_text = self.small_font.render(f"ID: {item_id}", True, LIGHT_GRAY)
        screen.blit(id_text, (self.detail_x + 20, 75))
        
        content_y = 110
        
        # Description
        if 'description' in self.selected_item:
            desc = self.selected_item['description']
            lines = self._wrap_text(desc, self.detail_width - 60)
            for line in lines[:3]:  # Limit to 3 lines
                desc_text = self.small_font.render(line, True, WHITE)
                screen.blit(desc_text, (self.detail_x + 20, content_y))
                content_y += 25
            content_y += 15
        
        # Category-specific details
        category = self.categories[self.current_category]
        if category == 'Heroes':
            self._draw_hero_details(screen, self.detail_x + 20, content_y, self.detail_width - 40)
        elif category == 'Units':
            self._draw_unit_details(screen, self.detail_x + 20, content_y, self.detail_width - 40)
        elif category == 'Spells':
            self._draw_spell_details(screen, self.detail_x + 20, content_y, self.detail_width - 40)
        elif category == 'Specialties':
            self._draw_specialty_details(screen, self.detail_x + 20, content_y, self.detail_width - 40)
        elif category == 'Items':
            self._draw_item_details(screen, self.detail_x + 20, content_y, self.detail_width - 40)
        else:
            # Generic display for Talents and others
            self._draw_generic_details(screen, self.detail_x + 20, content_y, self.detail_width - 40)
    
    def _draw_hero_details(self, screen, x, y, width):
        """Draw hero-specific details"""
        # Base Stats
        stats_title = self.text_font.render("Base Stats:", True, GREEN)
        screen.blit(stats_title, (x, y))
        y += 30
        
        stats = self.selected_item.get('base_stats', {})
        stats_list = [
            f"HP: {stats.get('hp', 0)}",
            f"Mana: {stats.get('mana', 0)}",
            f"Attack: {stats.get('attack', 0)}",
            f"Defense: {stats.get('defense', 0)}",
            f"Magic: {stats.get('magic', 0)}",
            f"Intelligence: {stats.get('intelligence', 0)}",
            f"Movement: {stats.get('movement', 0)}",
            f"Range: {stats.get('attack_range', 0)}"
        ]
        
        col = 0
        for stat in stats_list:
            stat_text = self.small_font.render(stat, True, WHITE)
            screen.blit(stat_text, (x + col * 200, y))
            col += 1
            if col >= 2:
                col = 0
                y += 25
        
        if col > 0:
            y += 25
        y += 15
        
        # Specialty
        specialty_title = self.text_font.render(f"Specialty: {self.selected_item.get('specialty_id', 'None')}", True, self.orange)
        screen.blit(specialty_title, (x, y))
        y += 30
        
        # Talent
        talent_title = self.text_font.render(f"Talent: {self.selected_item.get('talent_id', 'None')}", True, self.purple)
        screen.blit(talent_title, (x, y))
        y += 30
        
        # Abilities
        if 'abilities' in self.selected_item:
            abilities_title = self.text_font.render("Abilities:", True, BLUE)
            screen.blit(abilities_title, (x, y))
            y += 25
            for ability in self.selected_item['abilities']:
                ability_text = self.small_font.render(f"  • {ability}", True, WHITE)
                screen.blit(ability_text, (x, y))
                y += 20
    
    def _draw_unit_details(self, screen, x, y, width):
        """Draw unit-specific details"""
        # Tier and Type
        info = self.text_font.render(
            f"Tier {self.selected_item.get('tier', 0)} - {self.selected_item.get('type', 'Unknown')}", 
            True, self.orange
        )
        screen.blit(info, (x, y))
        y += 35
        
        # Stats
        stats = self.selected_item.get('stats', {})
        stats_list = [
            f"HP: {stats.get('hp', 0)}",
            f"Attack: {stats.get('attack', 0)}",
            f"Defense: {stats.get('defense', 0)}",
            f"Speed: {stats.get('speed', 0)}",
            f"Movement: {stats.get('movement', 0)}",
            f"Range: {stats.get('attack_range', 0)}"
        ]
        
        for stat in stats_list:
            stat_text = self.small_font.render(stat, True, WHITE)
            screen.blit(stat_text, (x, y))
            y += 25
        
        # Cost
        if 'cost' in self.selected_item:
            y += 10
            cost_title = self.text_font.render("Cost:", True, GOLD)
            screen.blit(cost_title, (x, y))
            y += 25
            cost = self.selected_item['cost']
            cost_text = self.small_font.render(f"  Gold: {cost.get('gold', 0)}", True, WHITE)
            screen.blit(cost_text, (x, y))
            y += 20
        
        # Abilities
        if 'abilities' in self.selected_item:
            y += 10
            abilities_title = self.text_font.render("Abilities:", True, BLUE)
            screen.blit(abilities_title, (x, y))
            y += 25
            for ability in self.selected_item['abilities']:
                ability_text = self.small_font.render(f"  • {ability}", True, WHITE)
                screen.blit(ability_text, (x, y))
                y += 20
    
    def _draw_spell_details(self, screen, x, y, width):
        """Draw spell-specific details"""
        # School and Tier
        school = self.selected_item.get('school', 'Unknown').title()
        tier = self.selected_item.get('tier', 0)
        info = self.text_font.render(f"{school} - Tier {tier}", True, self.purple)
        screen.blit(info, (x, y))
        y += 35
        
        # Cost and Range
        details = [
            f"Mana Cost: {self.selected_item.get('mana_cost', 0)}",
            f"Cast Range: {self.selected_item.get('cast_range', 0)}",
        ]
        
        if 'area_of_effect' in self.selected_item:
            details.append(f"AoE: {self.selected_item['area_of_effect']}")
        
        if 'cooldown' in self.selected_item:
            details.append(f"Cooldown: {self.selected_item['cooldown']}")
        
        for detail in details:
            detail_text = self.small_font.render(detail, True, WHITE)
            screen.blit(detail_text, (x, y))
            y += 25
        
        # Target
        if 'target' in self.selected_item:
            y += 10
            target_text = self.small_font.render(f"Target: {self.selected_item['target']}", True, LIGHT_GRAY)
            screen.blit(target_text, (x, y))
            y += 25
        
        # Effects
        if 'effects' in self.selected_item:
            y += 10
            effects_title = self.text_font.render("Effects:", True, BLUE)
            screen.blit(effects_title, (x, y))
            y += 25
            for effect in self.selected_item['effects']:
                effect_type = effect.get('type', 'unknown')
                effect_text = self.small_font.render(f"  • {effect_type}", True, WHITE)
                screen.blit(effect_text, (x, y))
                y += 20
    
    def _draw_specialty_details(self, screen, x, y, width):
        """Draw specialty-specific details"""
        # Category
        if 'category' in self.selected_item:
            category = self.text_font.render(f"Category: {self.selected_item['category']}", True, self.orange)
            screen.blit(category, (x, y))
            y += 35
        
        # Effects
        if 'effects' in self.selected_item:
            effects_title = self.text_font.render("Effects:", True, BLUE)
            screen.blit(effects_title, (x, y))
            y += 25
            
            for effect in self.selected_item['effects']:
                effect_type = effect.get('type', 'unknown')
                effect_text = self.small_font.render(f"  • Type: {effect_type}", True, WHITE)
                screen.blit(effect_text, (x, y))
                y += 20
                
                # Show additional effect details
                if 'value' in effect:
                    value_text = self.small_font.render(f"    Value: {effect['value']}", True, LIGHT_GRAY)
                    screen.blit(value_text, (x, y))
                    y += 18
                if 'target' in effect:
                    target_text = self.small_font.render(f"    Target: {effect['target']}", True, LIGHT_GRAY)
                    screen.blit(target_text, (x, y))
                    y += 18
    
    def _draw_item_details(self, screen, x, y, width):
        """Draw item-specific details"""
        # Type and Tier
        item_type = self.selected_item.get('type', 'Unknown')
        tier = self.selected_item.get('tier', 'common')
        info = self.text_font.render(f"{item_type.title()} - {tier.title()}", True, self.orange)
        screen.blit(info, (x, y))
        y += 35
        
        # Slot
        if 'slot' in self.selected_item:
            slot_text = self.small_font.render(f"Slot: {self.selected_item['slot']}", True, WHITE)
            screen.blit(slot_text, (x, y))
            y += 25
        
        # Cost
        if 'cost' in self.selected_item:
            cost_text = self.small_font.render(f"Cost: {self.selected_item['cost']} gold", True, GOLD)
            screen.blit(cost_text, (x, y))
            y += 25
        
        # Effects
        if 'effects' in self.selected_item:
            y += 10
            effects_title = self.text_font.render("Effects:", True, BLUE)
            screen.blit(effects_title, (x, y))
            y += 25
            
            for effect in self.selected_item['effects']:
                effect_type = effect.get('type', 'unknown')
                effect_text = self.small_font.render(f"  • {effect_type}", True, WHITE)
                screen.blit(effect_text, (x, y))
                y += 20
                
                if 'stat' in effect:
                    stat_text = self.small_font.render(f"    {effect['stat']}: +{effect.get('value', 0)}", True, LIGHT_GRAY)
                    screen.blit(stat_text, (x, y))
                    y += 18
    
    def _draw_generic_details(self, screen, x, y, width):
        """Draw generic details for items without specific handlers"""
        y_start = y
        for key, value in self.selected_item.items():
            if key in ['id', 'name', 'description']:
                continue
            
            if y > SCREEN_HEIGHT - 100:
                break
            
            # Key
            key_text = self.text_font.render(f"{key}:", True, GOLD)
            screen.blit(key_text, (x, y))
            y += 25
            
            # Value
            value_str = self._format_value(value)
            if isinstance(value, (dict, list)) and len(str(value)) > 100:
                # Multi-line for complex values
                lines = self._wrap_text(value_str, width - 40)
                for line in lines[:5]:  # Limit to 5 lines
                    value_text = self.small_font.render(line, True, WHITE)
                    screen.blit(value_text, (x + 20, y))
                    y += 20
            else:
                value_text = self.small_font.render(value_str, True, WHITE)
                screen.blit(value_text, (x + 20, y))
                y += 25
            
            y += 5  # Extra spacing between fields
    
    def _format_value(self, value):
        """Format a value for display"""
        if isinstance(value, dict):
            return str(value)
        elif isinstance(value, list):
            if len(value) > 0 and isinstance(value[0], dict):
                return f"[{len(value)} items]"
            return ", ".join(str(v) for v in value)
        elif value is None:
            return "None"
        return str(value)
    
    def _wrap_text(self, text, max_width):
        """Wrap text to fit within max_width pixels"""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            test_surface = self.small_font.render(test_line, True, WHITE)
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def _draw_back_button(self, screen):
        """Draw back to menu button"""
        button_rect = pygame.Rect(20, SCREEN_HEIGHT - 70, 150, 50)
        
        # Check hover
        mouse_pos = pygame.mouse.get_pos()
        is_hover = button_rect.collidepoint(mouse_pos)
        
        color = (100, 100, 100) if is_hover else (60, 60, 60)
        pygame.draw.rect(screen, color, button_rect)
        pygame.draw.rect(screen, WHITE, button_rect, 2)
        
        text = self.text_font.render("Back to Menu", True, WHITE)
        text_rect = text.get_rect(center=button_rect.center)
        screen.blit(text, text_rect)
