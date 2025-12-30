"""
Data Viewer - Visual browser for JSON game data

This tool provides a graphical interface to browse and inspect
all game data loaded from JSON files.
"""

import pygame
import sys
from game.data import get_data_loader, get_all_heroes, get_all_units, get_all_spells

# Initialize pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Game Data Viewer")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
DARK_GRAY = (50, 50, 50)
LIGHT_GRAY = (200, 200, 200)
BLUE = (100, 150, 255)
GREEN = (100, 255, 100)
RED = (255, 100, 100)
GOLD = (255, 215, 0)
PURPLE = (200, 100, 255)
ORANGE = (255, 165, 0)

# Fonts
title_font = pygame.font.Font(None, 48)
header_font = pygame.font.Font(None, 32)
text_font = pygame.font.Font(None, 24)
small_font = pygame.font.Font(None, 20)

# Data categories
CATEGORIES = ['Heroes', 'Units', 'Spells', 'Specialties', 'Talents', 'Items']
current_category = 0
scroll_offset = 0
selected_item = None

# Load all data
loader = get_data_loader()


def get_category_data(category: str):
    """Get all data for a category"""
    category_map = {
        'Heroes': 'heroes',
        'Units': 'units',
        'Spells': 'spells',
        'Specialties': 'specialties',
        'Talents': 'talents',
        'Items': 'items'
    }
    return loader.get_all(category_map[category])


def draw_sidebar():
    """Draw category sidebar"""
    sidebar_width = 200
    pygame.draw.rect(screen, DARK_GRAY, (0, 0, sidebar_width, SCREEN_HEIGHT))
    
    # Title
    title = header_font.render("Categories", True, GOLD)
    screen.blit(title, (20, 20))
    
    # Category buttons
    y = 80
    for i, category in enumerate(CATEGORIES):
        color = BLUE if i == current_category else GRAY
        pygame.draw.rect(screen, color, (10, y, sidebar_width - 20, 40))
        pygame.draw.rect(screen, WHITE, (10, y, sidebar_width - 20, 40), 2)
        
        text = text_font.render(category, True, WHITE)
        text_rect = text.get_rect(center=(sidebar_width // 2, y + 20))
        screen.blit(text, text_rect)
        
        y += 50
    
    # Stats at bottom
    stats = loader.get_stats()
    y = SCREEN_HEIGHT - 200
    stats_title = small_font.render("Data Stats:", True, WHITE)
    screen.blit(stats_title, (20, y))
    y += 25
    
    for data_type, count in stats.items():
        stat_text = small_font.render(f"{data_type}: {count}", True, LIGHT_GRAY)
        screen.blit(stat_text, (20, y))
        y += 20


def draw_item_list():
    """Draw list of items in current category"""
    list_x = 220
    list_width = 300
    
    # Header
    pygame.draw.rect(screen, DARK_GRAY, (list_x, 0, list_width, 60))
    category_name = CATEGORIES[current_category]
    header = header_font.render(category_name, True, GOLD)
    screen.blit(header, (list_x + 10, 15))
    
    # Get items
    items = get_category_data(category_name)
    
    # Draw items
    y = 70 - scroll_offset
    for item in items:
        if y > 50 and y < SCREEN_HEIGHT - 40:
            # Background
            is_selected = selected_item == item
            bg_color = BLUE if is_selected else GRAY
            pygame.draw.rect(screen, bg_color, (list_x + 5, y, list_width - 10, 60))
            pygame.draw.rect(screen, WHITE, (list_x + 5, y, list_width - 10, 60), 2)
            
            # Name
            name = item.get('name', item.get('id', 'Unknown'))
            name_text = text_font.render(name, True, WHITE)
            screen.blit(name_text, (list_x + 15, y + 5))
            
            # ID
            item_id = item.get('id', '')
            id_text = small_font.render(f"ID: {item_id}", True, LIGHT_GRAY)
            screen.blit(id_text, (list_x + 15, y + 30))
        
        y += 70


def draw_item_details():
    """Draw detailed view of selected item"""
    if not selected_item:
        return
    
    detail_x = 540
    detail_width = SCREEN_WIDTH - detail_x - 20
    
    # Background
    pygame.draw.rect(screen, DARK_GRAY, (detail_x, 20, detail_width, SCREEN_HEIGHT - 40))
    pygame.draw.rect(screen, GOLD, (detail_x, 20, detail_width, SCREEN_HEIGHT - 40), 3)
    
    # Scroll for long content
    content_y = 40
    
    # Name
    name = selected_item.get('name', 'Unknown')
    name_text = header_font.render(name, True, GOLD)
    screen.blit(name_text, (detail_x + 20, content_y))
    content_y += 50
    
    # ID
    item_id = selected_item.get('id', '')
    id_text = small_font.render(f"ID: {item_id}", True, LIGHT_GRAY)
    screen.blit(id_text, (detail_x + 20, content_y))
    content_y += 30
    
    # Description
    if 'description' in selected_item:
        desc = selected_item['description']
        # Word wrap
        words = desc.split()
        line = ""
        for word in words:
            test_line = line + word + " "
            if text_font.size(test_line)[0] < detail_width - 60:
                line = test_line
            else:
                desc_text = small_font.render(line, True, WHITE)
                screen.blit(desc_text, (detail_x + 20, content_y))
                content_y += 25
                line = word + " "
        if line:
            desc_text = small_font.render(line, True, WHITE)
            screen.blit(desc_text, (detail_x + 20, content_y))
        content_y += 40
    
    # Stats/Attributes
    category = CATEGORIES[current_category]
    
    if category == 'Heroes':
        draw_hero_details(selected_item, detail_x + 20, content_y, detail_width - 40)
    elif category == 'Units':
        draw_unit_details(selected_item, detail_x + 20, content_y, detail_width - 40)
    elif category == 'Spells':
        draw_spell_details(selected_item, detail_x + 20, content_y, detail_width - 40)


def draw_hero_details(hero, x, y, width):
    """Draw hero-specific details"""
    # Base Stats
    stats_title = text_font.render("Base Stats:", True, GREEN)
    screen.blit(stats_title, (x, y))
    y += 30
    
    stats = hero.get('base_stats', {})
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
        stat_text = small_font.render(stat, True, WHITE)
        screen.blit(stat_text, (x + col * 200, y))
        col += 1
        if col >= 2:
            col = 0
            y += 25
    
    if col > 0:
        y += 25
    y += 15
    
    # Specialty
    specialty_title = text_font.render(f"Specialty: {hero.get('specialty_id', 'None')}", True, ORANGE)
    screen.blit(specialty_title, (x, y))
    y += 30
    
    # Talent
    talent_title = text_font.render(f"Talent: {hero.get('talent_id', 'None')}", True, PURPLE)
    screen.blit(talent_title, (x, y))
    y += 30
    
    # Abilities
    if 'abilities' in hero:
        abilities_title = text_font.render("Abilities:", True, BLUE)
        screen.blit(abilities_title, (x, y))
        y += 25
        for ability in hero['abilities']:
            ability_text = small_font.render(f"  • {ability}", True, WHITE)
            screen.blit(ability_text, (x, y))
            y += 20


def draw_unit_details(unit, x, y, width):
    """Draw unit-specific details"""
    # Tier and Type
    info = text_font.render(f"Tier {unit.get('tier', 0)} - {unit.get('type', 'Unknown')}", True, ORANGE)
    screen.blit(info, (x, y))
    y += 35
    
    # Stats
    stats = unit.get('stats', {})
    stats_list = [
        f"HP: {stats.get('hp', 0)}",
        f"Attack: {stats.get('attack', 0)}",
        f"Defense: {stats.get('defense', 0)}",
        f"Speed: {stats.get('speed', 0)}",
        f"Movement: {stats.get('movement', 0)}",
        f"Range: {stats.get('attack_range', 0)}"
    ]
    
    for stat in stats_list:
        stat_text = small_font.render(stat, True, WHITE)
        screen.blit(stat_text, (x, y))
        y += 25
    
    # Cost
    if 'cost' in unit:
        y += 10
        cost_title = text_font.render("Cost:", True, GOLD)
        screen.blit(cost_title, (x, y))
        y += 25
        cost = unit['cost']
        cost_text = small_font.render(f"  Gold: {cost.get('gold', 0)}", True, WHITE)
        screen.blit(cost_text, (x, y))


def draw_spell_details(spell, x, y, width):
    """Draw spell-specific details"""
    # School and Tier
    info = text_font.render(f"{spell.get('school', 'Unknown').title()} - Tier {spell.get('tier', 0)}", True, PURPLE)
    screen.blit(info, (x, y))
    y += 35
    
    # Cost and Range
    details = [
        f"Mana Cost: {spell.get('mana_cost', 0)}",
        f"Cast Range: {spell.get('cast_range', 0)}",
    ]
    
    if 'area_of_effect' in spell:
        details.append(f"AoE: {spell['area_of_effect']}")
    
    for detail in details:
        detail_text = small_font.render(detail, True, WHITE)
        screen.blit(detail_text, (x, y))
        y += 25
    
    # Effects
    if 'effects' in spell:
        y += 10
        effects_title = text_font.render("Effects:", True, BLUE)
        screen.blit(effects_title, (x, y))
        y += 25
        for effect in spell['effects']:
            effect_type = effect.get('type', 'unknown')
            effect_text = small_font.render(f"  • {effect_type}", True, WHITE)
            screen.blit(effect_text, (x, y))
            y += 20


def handle_click(pos):
    """Handle mouse click"""
    global current_category, selected_item, scroll_offset
    
    # Check category sidebar
    if pos[0] < 200:
        y = 80
        for i in range(len(CATEGORIES)):
            if y <= pos[1] <= y + 40:
                current_category = i
                selected_item = None
                scroll_offset = 0
                return
            y += 50
    
    # Check item list
    elif 220 <= pos[0] <= 520:
        items = get_category_data(CATEGORIES[current_category])
        y = 70 - scroll_offset
        for item in items:
            if y <= pos[1] <= y + 60:
                selected_item = item
                return
            y += 70


def main():
    """Main viewer loop"""
    global scroll_offset
    
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_UP:
                    scroll_offset = max(0, scroll_offset - 70)
                elif event.key == pygame.K_DOWN:
                    scroll_offset += 70
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    handle_click(event.pos)
                elif event.button == 4:  # Scroll up
                    scroll_offset = max(0, scroll_offset - 70)
                elif event.button == 5:  # Scroll down
                    scroll_offset += 70
        
        # Clear screen
        screen.fill(BLACK)
        
        # Draw UI
        draw_sidebar()
        draw_item_list()
        draw_item_details()
        
        # Instructions
        inst_text = small_font.render("Click categories/items to browse | Scroll with mouse wheel | ESC to exit", True, GRAY)
        inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20))
        screen.blit(inst_text, inst_rect)
        
        # Update display
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
