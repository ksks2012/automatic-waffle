"""
Visual comparison of hero templates
"""

from game.entities import (
    create_warrior_hero, create_mage_hero, 
    create_ranger_hero, create_cleric_hero
)


def print_hero_comparison():
    """Print a visual comparison of all hero templates"""
    
    heroes = [
        create_warrior_hero("Warrior"),
        create_mage_hero("Mage"),
        create_ranger_hero("Ranger"),
        create_cleric_hero("Cleric")
    ]
    
    print("\n" + "=" * 100)
    print(" " * 35 + "HERO TEMPLATES COMPARISON")
    print("=" * 100)
    
    # Header
    print(f"\n{'Attribute':<20} {'Warrior':<15} {'Mage':<15} {'Ranger':<15} {'Cleric':<15}")
    print("-" * 100)
    
    # Stats
    attributes = [
        ('HP', 'max_hp'),
        ('Mana', 'max_mana'),
        ('Attack', 'attack'),
        ('Defense', 'defense'),
        ('Magic', 'magic'),
        ('Intelligence', 'intelligence'),
        ('Movement', 'movement'),
        ('Attack Range', 'attack_range'),
    ]
    
    for display_name, attr_name in attributes:
        values = [str(getattr(hero, attr_name)) for hero in heroes]
        print(f"{display_name:<20} {values[0]:<15} {values[1]:<15} {values[2]:<15} {values[3]:<15}")
    
    print("-" * 100)
    
    # Derived stats
    print("\nDerived Stats:")
    print("-" * 100)
    print(f"{'Attribute':<20} {'Warrior':<15} {'Mage':<15} {'Ranger':<15} {'Cleric':<15}")
    print("-" * 100)
    
    derived = [
        ('Magic Defense', 'get_magic_defense'),
        ('Mana Regen/Turn', 'get_mana_regen'),
        ('Total Attack Power', 'get_total_attack_power'),
    ]
    
    for display_name, method_name in derived:
        values = [str(getattr(hero, method_name)()) for hero in heroes]
        print(f"{display_name:<20} {values[0]:<15} {values[1]:<15} {values[2]:<15} {values[3]:<15}")
    
    print("-" * 100)
    
    # Specialty and Talent
    print("\nSpecialization:")
    print("-" * 100)
    print(f"{'Attribute':<20} {'Warrior':<15} {'Mage':<15} {'Ranger':<15} {'Cleric':<15}")
    print("-" * 100)
    
    specs = [
        ('Specialty', 'specialty'),
        ('Talent', 'talent'),
    ]
    
    for display_name, attr_name in specs:
        values = [getattr(hero, attr_name) for hero in heroes]
        print(f"{display_name:<20} {values[0]:<15} {values[1]:<15} {values[2]:<15} {values[3]:<15}")
    
    print("=" * 100)
    
    # Hero roles
    print("\nHero Roles & Playstyle:")
    print("-" * 100)
    
    roles = {
        "Warrior": "Tank/Melee DPS - High HP and defense, excels in close combat",
        "Mage": "Magic DPS - High magic damage and large mana pool, attacks from range",
        "Ranger": "Physical Ranged DPS - Balanced stats with good mobility and range",
        "Cleric": "Support/Healer - Balanced with support magic capabilities"
    }
    
    for hero_name, description in roles.items():
        print(f"\n{hero_name:>8}: {description}")
    
    print("\n" + "=" * 100 + "\n")


def print_attribute_details():
    """Print detailed explanation of attributes"""
    
    print("\n" + "=" * 100)
    print(" " * 35 + "ATTRIBUTE DETAILS")
    print("=" * 100)
    
    details = {
        "Attack (攻擊)": "Physical attack power - determines physical damage dealt",
        "Defense (防禦)": "Physical defense - reduces physical damage taken",
        "Magic (魔法)": "Magic power - determines magic damage dealt",
        "Intelligence (智力)": "Affects magic defense and mana regeneration rate",
        "HP (生命值)": "Hit points - when reaches 0, hero is defeated",
        "Mana (魔力值)": "Mana points - resource for casting spells",
        "Magic Defense": "Calculated as Intelligence // 2 - reduces magic damage",
        "Mana Regen": "Calculated as max(1, Intelligence // 5) - mana restored per turn",
        "Total Attack Power": "Attack + Magic - combined offensive capability"
    }
    
    for attr, description in details.items():
        print(f"\n{attr:>20}: {description}")
    
    print("\n" + "=" * 100)
    
    print("\nSpecialty & Talent System:")
    print("-" * 100)
    print("""
Specialty (特長) - Primary hero class/role:
  - WARRIOR: High physical combat capabilities
  - MAGE: High magical capabilities  
  - RANGER: Balanced ranged combat
  - CLERIC: Support and healing focus
  - ASSASSIN: (Reserved for future implementation)

Talent (天賦) - Innate ability focus:
  - OFFENSIVE: Enhanced attack capabilities
  - DEFENSIVE: Enhanced defensive capabilities
  - MAGIC: Enhanced magical abilities
  - SUPPORT: Enhanced support abilities
  - UTILITY: Enhanced utility abilities

Note: Specialty and Talent systems are prepared for future expansion.
Currently stored but not actively affecting gameplay.
    """)
    
    print("=" * 100 + "\n")


if __name__ == "__main__":
    print_hero_comparison()
    print_attribute_details()
