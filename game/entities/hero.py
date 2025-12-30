"""
Hero class for player characters with extended attributes
"""

from typing import Optional, Dict, Any
from game.entities.unit import Unit, UnitType


class HeroSpecialty:
    """Hero specialty enumeration - for future expansion"""
    WARRIOR = "warrior"
    MAGE = "mage"
    RANGER = "ranger"
    CLERIC = "cleric"
    ASSASSIN = "assassin"


class HeroTalent:
    """Hero talent enumeration - for future expansion"""
    OFFENSIVE = "offensive"
    DEFENSIVE = "defensive"
    MAGIC = "magic"
    SUPPORT = "support"
    UTILITY = "utility"


class Hero(Unit):
    """
    Hero class with extended attributes
    
    Attributes:
        attack: Attack power (物理攻擊力)
        defense: Defense value (物理防禦力)
        magic: Magic power (魔法攻擊力)
        intelligence: Intelligence (智力，影響魔法防禦和魔力恢復)
        max_hp: Maximum hit points (最大生命值)
        hp: Current hit points (當前生命值)
        max_mana: Maximum mana points (最大魔力值)
        mana: Current mana points (當前魔力值)
        specialty: Hero specialty (特長，用於未來擴展)
        talent: Hero talent (天賦，用於未來擴展)
    """
    
    def __init__(self, name: str, 
                 hp: int = 100,
                 attack: int = 10, 
                 defense: int = 5,
                 magic: int = 5,
                 intelligence: int = 5,
                 mana: int = 50,
                 movement: int = 3,
                 attack_range: int = 1,
                 specialty: Optional[str] = None,
                 talent: Optional[str] = None):
        """
        Initialize a hero
        
        Args:
            name: Hero name
            hp: Hit points (生命值)
            attack: Physical attack power (攻擊)
            defense: Physical defense (防禦)
            magic: Magic power (魔法)
            intelligence: Intelligence (智力)
            mana: Mana points (魔力值)
            movement: Movement range per turn
            attack_range: Attack range in hexes
            specialty: Hero specialty (特長)
            talent: Hero talent (天賦)
        """
        # Initialize base Unit class
        super().__init__(name, UnitType.PLAYER, hp, attack, defense, movement, attack_range)
        
        # Extended attributes
        self.magic = magic
        self.intelligence = intelligence
        
        # Mana system
        self.max_mana = mana
        self.mana = mana
        
        # Specialty and Talent (for future expansion)
        self.specialty = specialty
        self.talent = talent
        
        # Additional properties for future expansion
        self.specialty_level = 1  # Specialty mastery level
        self.talent_points = 0    # Available talent points
        self.experience = 0       # Experience points
        self.level = 1            # Hero level
        
    def get_magic_defense(self) -> int:
        """Calculate magic defense based on intelligence"""
        return self.intelligence // 2
    
    def get_mana_regen(self) -> int:
        """Calculate mana regeneration based on intelligence"""
        return max(1, self.intelligence // 5)
    
    def use_mana(self, amount: int) -> bool:
        """
        Use mana for spells
        
        Args:
            amount: Mana cost
            
        Returns:
            True if mana was available and used, False otherwise
        """
        if self.mana >= amount:
            self.mana -= amount
            return True
        return False
    
    def restore_mana(self, amount: int):
        """Restore mana"""
        self.mana = min(self.max_mana, self.mana + amount)
    
    def get_mana_percentage(self) -> float:
        """Get mana as percentage"""
        return self.mana / self.max_mana if self.max_mana > 0 else 0.0
    
    def regenerate_mana(self):
        """Regenerate mana at end of turn"""
        regen_amount = self.get_mana_regen()
        self.restore_mana(regen_amount)
    
    def take_magic_damage(self, damage: int) -> int:
        """
        Take magic damage with magic defense
        
        Args:
            damage: Incoming magic damage
            
        Returns:
            Actual damage dealt
        """
        magic_defense = self.get_magic_defense()
        actual_damage = max(1, damage - magic_defense)
        self.hp = max(0, self.hp - actual_damage)
        return actual_damage
    
    def get_total_attack_power(self) -> int:
        """Get total attack power (physical + magic)"""
        return self.attack + self.magic
    
    def full_restore(self):
        """Fully restore HP and mana (for rest areas)"""
        self.hp = self.max_hp
        self.mana = self.max_mana
    
    def get_stats_dict(self) -> Dict[str, Any]:
        """Get hero stats as dictionary for display"""
        return {
            'name': self.name,
            'level': self.level,
            'hp': self.hp,
            'max_hp': self.max_hp,
            'mana': self.mana,
            'max_mana': self.max_mana,
            'attack': self.attack,
            'defense': self.defense,
            'magic': self.magic,
            'intelligence': self.intelligence,
            'specialty': self.specialty,
            'talent': self.talent,
            'movement': self.movement,
            'attack_range': self.attack_range
        }
    
    def __repr__(self):
        return (f"Hero {self.name} (Lv.{self.level}): "
                f"HP={self.hp}/{self.max_hp}, Mana={self.mana}/{self.max_mana}, "
                f"ATK={self.attack}, DEF={self.defense}, MAG={self.magic}, INT={self.intelligence}")
    
    @staticmethod
    def create_warrior(name: str = "Warrior") -> 'Hero':
        """Create a warrior hero - high HP, attack and defense"""
        return Hero(
            name=name,
            hp=120,
            attack=15,
            defense=10,
            magic=3,
            intelligence=3,
            mana=30,
            movement=3,
            attack_range=1,
            specialty=HeroSpecialty.WARRIOR,
            talent=HeroTalent.OFFENSIVE
        )
    
    @staticmethod
    def create_mage(name: str = "Mage") -> 'Hero':
        """Create a mage hero - high magic and intelligence"""
        return Hero(
            name=name,
            hp=80,
            attack=5,
            defense=3,
            magic=20,
            intelligence=18,
            mana=100,
            movement=2,
            attack_range=3,
            specialty=HeroSpecialty.MAGE,
            talent=HeroTalent.MAGIC
        )
    
    @staticmethod
    def create_ranger(name: str = "Ranger") -> 'Hero':
        """Create a ranger hero - balanced with good range"""
        return Hero(
            name=name,
            hp=100,
            attack=12,
            defense=6,
            magic=8,
            intelligence=10,
            mana=60,
            movement=4,
            attack_range=3,
            specialty=HeroSpecialty.RANGER,
            talent=HeroTalent.UTILITY
        )
    
    @staticmethod
    def create_cleric(name: str = "Cleric") -> 'Hero':
        """Create a cleric hero - balanced with support focus"""
        return Hero(
            name=name,
            hp=100,
            attack=8,
            defense=8,
            magic=15,
            intelligence=15,
            mana=80,
            movement=2,
            attack_range=1,
            specialty=HeroSpecialty.CLERIC,
            talent=HeroTalent.SUPPORT
        )

