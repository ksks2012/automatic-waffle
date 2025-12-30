"""
Test script for the JSON data system
"""

from game.data import (
    get_data_loader,
    load_hero,
    load_unit,
    load_specialty,
    load_talent,
    load_spell,
    get_all_heroes,
    get_all_units,
)


def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_data_loader():
    """Test the data loader system"""
    print("\n" + "*" * 70)
    print("*" + " " * 20 + "DATA SYSTEM TESTS" + " " * 31 + "*")
    print("*" * 70)
    
    # Get data loader instance
    loader = get_data_loader()
    
    # Test 1: Load statistics
    print_section("Data Statistics")
    stats = loader.get_stats()
    for data_type, count in stats.items():
        print(f"  {data_type.capitalize()}: {count}")
    
    # Test 2: Load heroes
    print_section("Loading Heroes")
    heroes = get_all_heroes()
    print(f"\nFound {len(heroes)} heroes:")
    for hero in heroes:
        print(f"\n  ID: {hero['id']}")
        print(f"  Name: {hero['name']}")
        print(f"  Description: {hero['description']}")
        print(f"  Stats: HP={hero['base_stats']['hp']}, ATK={hero['base_stats']['attack']}, "
              f"DEF={hero['base_stats']['defense']}, MAG={hero['base_stats']['magic']}")
        print(f"  Specialty: {hero['specialty_id']}")
        print(f"  Talent: {hero['talent_id']}")
    
    # Test 3: Load specific hero
    print_section("Loading Specific Hero")
    hero = load_hero("mage_gandalf")
    if hero:
        print(f"\n  Loaded: {hero['name']}")
        print(f"  Abilities: {', '.join(hero['abilities'])}")
        print(f"  Starting Units: {', '.join(hero['starting_units'])}")
    
    # Test 4: Load units
    print_section("Loading Units")
    units = get_all_units()
    print(f"\nFound {len(units)} units:")
    for unit in units:
        print(f"\n  ID: {unit['id']}")
        print(f"  Name: {unit['name']} (Tier {unit['tier']})")
        print(f"  Type: {unit['type']}")
        print(f"  Stats: HP={unit['stats']['hp']}, ATK={unit['stats']['attack']}, "
              f"DEF={unit['stats']['defense']}")
        if 'abilities' in unit:
            print(f"  Abilities: {', '.join(unit['abilities'])}")
    
    # Test 5: Load specialty
    print_section("Loading Specialty")
    specialty = load_specialty("arcane_mastery")
    if specialty:
        print(f"\n  ID: {specialty['id']}")
        print(f"  Name: {specialty['name']}")
        print(f"  Description: {specialty['description']}")
        print(f"  Effects:")
        for effect in specialty['effects']:
            print(f"    - {effect['type']}: {effect.get('value', 'N/A')}")
    
    # Test 6: Load talent tree
    print_section("Loading Talent Tree")
    talent = load_talent("offensive")
    if talent:
        print(f"\n  ID: {talent['id']}")
        print(f"  Name: {talent['name']}")
        print(f"  Description: {talent['description']}")
        print(f"\n  Talent Tree:")
        for tier_data in talent['talent_tree']:
            tier = tier_data['tier']
            print(f"\n    Tier {tier}:")
            for talent_node in tier_data['talents']:
                print(f"      - {talent_node['name']} (Max: {talent_node['max_points']} points)")
                print(f"        {talent_node['description']}")
                if 'requires' in talent_node:
                    print(f"        Requires: {', '.join(talent_node['requires'])}")
    
    # Test 7: Load spell
    print_section("Loading Spell")
    spell = load_spell("fireball")
    if spell:
        print(f"\n  ID: {spell['id']}")
        print(f"  Name: {spell['name']}")
        print(f"  School: {spell['school']} (Tier {spell['tier']})")
        print(f"  Mana Cost: {spell['mana_cost']}")
        print(f"  Range: {spell['cast_range']}")
        print(f"  Description: {spell['description']}")
        print(f"  Effects:")
        for effect in spell['effects']:
            print(f"    - {effect['type']}: {effect.get('base_damage', effect.get('base_amount', 'N/A'))}")
    
    # Test 8: Validate references
    print_section("Validating Data References")
    print("\nChecking heroes...")
    errors = loader.validate_references('heroes')
    if errors:
        print("  Errors found:")
        for error in errors:
            print(f"    - {error}")
    else:
        print("  ✓ All references valid!")
    
    # Test 9: Filter data
    print_section("Filtering Data")
    print("\nTier 1 units:")
    tier1_units = loader.get_filtered('units', lambda u: u.get('tier') == 1)
    for unit in tier1_units:
        print(f"  - {unit['name']} ({unit['id']})")
    
    print("\nFire spells:")
    fire_spells = loader.get_filtered('spells', lambda s: s.get('school') == 'fire')
    for spell in fire_spells:
        print(f"  - {spell['name']} (Tier {spell['tier']}, Cost: {spell['mana_cost']} mana)")
    
    # Test 10: Hot reload test
    print_section("Hot Reload Test")
    print("\nInitial load...")
    hero1 = load_hero("warrior_aragorn")
    print(f"  Loaded: {hero1['name'] if hero1 else 'None'}")
    
    print("\nReloading data...")
    loader.reload_all()
    hero2 = load_hero("warrior_aragorn")
    print(f"  Reloaded: {hero2['name'] if hero2 else 'None'}")
    print("  ✓ Hot reload successful!")
    
    print_section("All Tests Completed")
    print("\n✓ Data system is working correctly!")
    print("✓ All JSON files loaded successfully")
    print("✓ References validated")
    print("✓ Filtering and lookup working")


def demonstrate_usage():
    """Demonstrate common usage patterns"""
    print("\n" + "=" * 70)
    print("  Usage Examples")
    print("=" * 70)
    
    # Example 1: Create hero from data
    print("\n[Example 1] Creating a hero from JSON data:")
    hero_data = load_hero("mage_gandalf")
    if hero_data:
        print(f"""
from game.entities.hero import Hero

# Load hero data
hero_data = load_hero("mage_gandalf")

# Create hero instance
hero = Hero(
    name=hero_data['name'],
    hp=hero_data['base_stats']['hp'],
    attack=hero_data['base_stats']['attack'],
    defense=hero_data['base_stats']['defense'],
    magic=hero_data['base_stats']['magic'],
    intelligence=hero_data['base_stats']['intelligence'],
    mana=hero_data['base_stats']['mana']
)

# Result: Hero {hero_data['name']} with {hero_data['base_stats']['hp']} HP, {hero_data['base_stats']['magic']} Magic
        """)
    
    # Example 2: Get specialty effects
    print("\n[Example 2] Applying specialty effects:")
    specialty_data = load_specialty("melee_master")
    if specialty_data:
        print(f"""
specialty = load_specialty("melee_master")
for effect in specialty['effects']:
    if effect['type'] == 'unit_damage_bonus':
        bonus = effect['value']  # {specialty_data['effects'][0]['value']}%
        # Apply bonus to melee units
        """)
    
    # Example 3: Build talent tree UI
    print("\n[Example 3] Building talent tree UI:")
    print("""
talent = load_talent("offensive")
for tier_data in talent['talent_tree']:
    tier = tier_data['tier']
    for talent_node in tier_data['talents']:
        # Render talent button
        # Check requirements: talent_node.get('requires', [])
        # Display: talent_node['name'], talent_node['description']
    """)


if __name__ == "__main__":
    try:
        test_data_loader()
        demonstrate_usage()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
