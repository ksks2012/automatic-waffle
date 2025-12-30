"""
Visual demo of the Hero system with pygame display
"""

import pygame
import sys
from game.entities.hero import Hero, HeroSpecialty, HeroTalent

# Initialize pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Hero Stats Visualization")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 100, 100)
GREEN = (100, 255, 100)
BLUE = (100, 150, 255)
GOLD = (255, 215, 0)
PURPLE = (200, 100, 255)
GRAY = (150, 150, 150)
CYAN = (100, 255, 255)
ORANGE = (255, 165, 0)

# Fonts
title_font = pygame.font.Font(None, 48)
header_font = pygame.font.Font(None, 32)
text_font = pygame.font.Font(None, 24)
small_font = pygame.font.Font(None, 20)

# Create hero templates
heroes = [
    Hero.create_warrior("Aragorn"),
    Hero.create_mage("Gandalf"),
    Hero.create_ranger("Legolas"),
    Hero.create_cleric("Elrond"),
]

def draw_hero_card(surface, hero, x, y, width, height):
    """Draw a hero stats card"""
    # Card background
    pygame.draw.rect(surface, (30, 30, 40), (x, y, width, height))
    pygame.draw.rect(surface, GOLD, (x, y, width, height), 3)
    
    # Hero name
    name_text = header_font.render(hero.name, True, GOLD)
    surface.blit(name_text, (x + 10, y + 10))
    
    # Level
    level_text = small_font.render(f"Level {hero.level}", True, GRAY)
    surface.blit(level_text, (x + width - 80, y + 15))
    
    # Specialty and Talent
    spec_text = small_font.render(f"⚔ {hero.specialty.upper()}", True, ORANGE)
    surface.blit(spec_text, (x + 10, y + 45))
    
    talent_text = small_font.render(f"★ {hero.talent.upper()}", True, PURPLE)
    surface.blit(talent_text, (x + 10, y + 70))
    
    # Stats
    stats_y = y + 100
    
    # HP bar
    hp_text = text_font.render("HP:", True, WHITE)
    surface.blit(hp_text, (x + 10, stats_y))
    hp_value = text_font.render(f"{hero.hp}/{hero.max_hp}", True, RED)
    surface.blit(hp_value, (x + 60, stats_y))
    
    # HP bar graphic
    bar_x = x + 150
    bar_width = width - 160
    bar_height = 20
    pygame.draw.rect(surface, GRAY, (bar_x, stats_y, bar_width, bar_height))
    hp_ratio = hero.hp / hero.max_hp
    pygame.draw.rect(surface, RED, (bar_x, stats_y, int(bar_width * hp_ratio), bar_height))
    pygame.draw.rect(surface, WHITE, (bar_x, stats_y, bar_width, bar_height), 1)
    
    stats_y += 30
    
    # Mana bar
    mana_text = text_font.render("MP:", True, WHITE)
    surface.blit(mana_text, (x + 10, stats_y))
    mana_value = text_font.render(f"{hero.mana}/{hero.max_mana}", True, BLUE)
    surface.blit(mana_value, (x + 60, stats_y))
    
    # Mana bar graphic
    pygame.draw.rect(surface, GRAY, (bar_x, stats_y, bar_width, bar_height))
    mana_ratio = hero.mana / hero.max_mana
    pygame.draw.rect(surface, BLUE, (bar_x, stats_y, int(bar_width * mana_ratio), bar_height))
    pygame.draw.rect(surface, WHITE, (bar_x, stats_y, bar_width, bar_height), 1)
    
    stats_y += 40
    
    # Primary stats
    stat_spacing = 30
    
    # Attack
    atk_icon = "⚔"
    atk_text = text_font.render(f"{atk_icon} ATK:", True, RED)
    surface.blit(atk_text, (x + 10, stats_y))
    atk_value = text_font.render(str(hero.attack), True, WHITE)
    surface.blit(atk_value, (x + 100, stats_y))
    
    # Defense
    def_icon = "🛡"
    def_text = text_font.render(f"{def_icon} DEF:", True, GREEN)
    surface.blit(def_text, (x + 150, stats_y))
    def_value = text_font.render(str(hero.defense), True, WHITE)
    surface.blit(def_value, (x + 240, stats_y))
    
    stats_y += stat_spacing
    
    # Magic
    mag_icon = "✨"
    mag_text = text_font.render(f"{mag_icon} MAG:", True, PURPLE)
    surface.blit(mag_text, (x + 10, stats_y))
    mag_value = text_font.render(str(hero.magic), True, WHITE)
    surface.blit(mag_value, (x + 100, stats_y))
    
    # Intelligence
    int_icon = "📖"
    int_text = text_font.render(f"{int_icon} INT:", True, CYAN)
    surface.blit(int_text, (x + 150, stats_y))
    int_value = text_font.render(str(hero.intelligence), True, WHITE)
    surface.blit(int_value, (x + 240, stats_y))
    
    stats_y += stat_spacing + 10
    
    # Derived stats
    magic_def = hero.get_magic_defense()
    mana_regen = hero.get_mana_regen()
    
    derived_text = small_font.render(f"Magic Def: {magic_def} | Mana Regen: {mana_regen}/turn", True, GRAY)
    surface.blit(derived_text, (x + 10, stats_y))

def main():
    """Main demo loop"""
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # Clear screen
        screen.fill(BLACK)
        
        # Title
        title = title_font.render("HERO STATS SYSTEM", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 30))
        screen.blit(title, title_rect)
        
        # Instructions
        inst_text = small_font.render("Press ESC to exit", True, GRAY)
        inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, 70))
        screen.blit(inst_text, inst_rect)
        
        # Draw hero cards in 2x2 grid
        card_width = 450
        card_height = 280
        padding = 20
        start_x = (SCREEN_WIDTH - (card_width * 2 + padding)) // 2
        start_y = 100
        
        for i, hero in enumerate(heroes):
            row = i // 2
            col = i % 2
            x = start_x + col * (card_width + padding)
            y = start_y + row * (card_height + padding)
            draw_hero_card(screen, hero, x, y, card_width, card_height)
        
        # Update display
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
