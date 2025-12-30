"""
Test script for Hero class
"""

from game.entities.hero import (
    Hero, HeroSpecialty, HeroTalent,
    create_warrior_hero, create_mage_hero, create_ranger_hero, create_cleric_hero
)


def test_hero_creation():
    """Test basic hero creation"""
    print("=" * 60)
    print("Testing Hero Creation")
    print("=" * 60)
    
    # Create custom hero
    hero = Hero(
        name="Test Hero",
        hp=100,
        attack=12,
        defense=8,
        magic=10,
        intelligence=12,
        mana=60,
        specialty=HeroSpecialty.WARRIOR,
        talent=HeroTalent.OFFENSIVE
    )
    
    print(f"\nCustom Hero Created:")
    print(hero)
    print(f"Magic Defense: {hero.get_magic_defense()}")
    print(f"Mana Regen: {hero.get_mana_regen()}")
    print(f"Total Attack Power: {hero.get_total_attack_power()}")
    
    # Test stats dict
    stats = hero.get_stats_dict()
    print("\nHero Stats Dictionary:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


def test_hero_templates():
    """Test predefined hero templates"""
    print("\n" + "=" * 60)
    print("Testing Hero Templates")
    print("=" * 60)
    
    heroes = [
        create_warrior_hero("Aragorn"),
        create_mage_hero("Gandalf"),
        create_ranger_hero("Legolas"),
        create_cleric_hero("Elrond")
    ]
    
    for hero in heroes:
        print(f"\n{hero}")
        print(f"  Specialty: {hero.specialty}")
        print(f"  Talent: {hero.talent}")
        print(f"  Magic Defense: {hero.get_magic_defense()}")
        print(f"  Mana Regen: {hero.get_mana_regen()}/turn")


def test_mana_system():
    """Test mana usage and regeneration"""
    print("\n" + "=" * 60)
    print("Testing Mana System")
    print("=" * 60)
    
    mage = create_mage_hero("Merlin")
    print(f"\nInitial state: {mage}")
    
    # Use mana
    print("\nUsing 30 mana for spell...")
    if mage.use_mana(30):
        print(f"Spell cast! Remaining mana: {mage.mana}/{mage.max_mana}")
    
    # Try to use more mana than available
    print("\nTrying to use 100 mana (should fail)...")
    if not mage.use_mana(100):
        print("Not enough mana!")
    
    # Regenerate mana
    print("\nRegenerating mana...")
    mage.regenerate_mana()
    print(f"After regen: Mana {mage.mana}/{mage.max_mana}")
    
    # Restore mana
    print("\nRestoring 50 mana...")
    mage.restore_mana(50)
    print(f"After restore: Mana {mage.mana}/{mage.max_mana}")
    
    # Full restore
    print("\nFull restore (rest area)...")
    mage.hp = 50
    mage.mana = 30
    print(f"Before: HP={mage.hp}/{mage.max_hp}, Mana={mage.mana}/{mage.max_mana}")
    mage.full_restore()
    print(f"After: HP={mage.hp}/{mage.max_hp}, Mana={mage.mana}/{mage.max_mana}")


def test_damage_system():
    """Test physical and magic damage"""
    print("\n" + "=" * 60)
    print("Testing Damage System")
    print("=" * 60)
    
    warrior = create_warrior_hero("Tank")
    print(f"\nWarrior: {warrior}")
    
    # Take physical damage
    print("\nTaking 20 physical damage...")
    damage_dealt = warrior.take_damage(20)
    print(f"Damage dealt: {damage_dealt} (after defense)")
    print(f"HP: {warrior.hp}/{warrior.max_hp}")
    
    # Take magic damage
    print("\nTaking 20 magic damage...")
    magic_damage_dealt = warrior.take_magic_damage(20)
    print(f"Magic damage dealt: {magic_damage_dealt} (after magic defense)")
    print(f"HP: {warrior.hp}/{warrior.max_hp}")
    
    # Heal
    print("\nHealing 30 HP...")
    warrior.heal(30)
    print(f"HP: {warrior.hp}/{warrior.max_hp}")


def test_specialty_and_talent():
    """Test specialty and talent system"""
    print("\n" + "=" * 60)
    print("Testing Specialty and Talent System")
    print("=" * 60)
    
    print("\nAvailable Specialties:")
    for attr in dir(HeroSpecialty):
        if not attr.startswith('_'):
            print(f"  - {attr}: {getattr(HeroSpecialty, attr)}")
    
    print("\nAvailable Talents:")
    for attr in dir(HeroTalent):
        if not attr.startswith('_'):
            print(f"  - {attr}: {getattr(HeroTalent, attr)}")
    
    # Create hero with specific specialty and talent
    custom = Hero(
        name="Custom",
        specialty=HeroSpecialty.ASSASSIN,
        talent=HeroTalent.UTILITY
    )
    print(f"\nCustom Hero: {custom.name}")
    print(f"  Specialty: {custom.specialty}")
    print(f"  Talent: {custom.talent}")
    print(f"  Specialty Level: {custom.specialty_level}")
    print(f"  Talent Points: {custom.talent_points}")


def main():
    """Run all tests"""
    print("\n")
    print("*" * 60)
    print("*" + " " * 18 + "HERO CLASS TESTS" + " " * 24 + "*")
    print("*" * 60)
    
    test_hero_creation()
    test_hero_templates()
    test_mana_system()
    test_damage_system()
    test_specialty_and_talent()
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
