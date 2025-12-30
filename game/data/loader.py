"""
Data Loader - JSON-based data management system

This module provides a centralized system for loading and managing game data
from JSON files. It supports hot-reloading, validation, and ID-based referencing.
"""

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path


class DataLoadError(Exception):
    """Exception raised when data loading fails"""
    pass


class DataLoader:
    """
    Central data management system for loading JSON game data
    
    Features:
    - Loads data from JSON files
    - Validates data structure
    - Provides ID-based lookup
    - Supports hot-reloading for development
    - Caches loaded data for performance
    """
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize data loader
        
        Args:
            data_dir: Directory containing JSON data files
        """
        self.data_dir = Path(data_dir)
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._loaded_files: Dict[str, float] = {}  # filename -> modification time
        
        # Validate data directory exists
        if not self.data_dir.exists():
            raise DataLoadError(f"Data directory not found: {self.data_dir}")
    
    def load_data(self, filename: str, force_reload: bool = False) -> Dict[str, List[Dict]]:
        """
        Load data from JSON file
        
        Args:
            filename: Name of JSON file (e.g., "heroes.json")
            force_reload: Force reload even if cached
            
        Returns:
            Dictionary containing the loaded data
            
        Raises:
            DataLoadError: If file cannot be loaded or parsed
        """
        file_path = self.data_dir / filename
        
        # Check if file exists
        if not file_path.exists():
            raise DataLoadError(f"Data file not found: {file_path}")
        
        # Get file modification time
        mtime = file_path.stat().st_mtime
        
        # Check cache (if not forcing reload and file hasn't changed)
        if not force_reload and filename in self._cache:
            if self._loaded_files.get(filename) == mtime:
                return self._cache[filename]
        
        # Load JSON file
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise DataLoadError(f"Invalid JSON in {filename}: {e}")
        except Exception as e:
            raise DataLoadError(f"Error loading {filename}: {e}")
        
        # Cache data
        self._cache[filename] = data
        self._loaded_files[filename] = mtime
        
        return data
    
    def get_by_id(self, data_type: str, item_id: str) -> Optional[Dict[str, Any]]:
        """
        Get item by ID from loaded data
        
        Args:
            data_type: Type of data (e.g., "heroes", "units")
            item_id: Unique ID of the item
            
        Returns:
            Item dictionary or None if not found
        """
        filename = f"{data_type}.json"
        
        try:
            data = self.load_data(filename)
        except DataLoadError:
            return None
        
        # Find item with matching ID
        items = data.get(data_type, [])
        for item in items:
            if item.get('id') == item_id:
                return item
        
        return None
    
    def get_all(self, data_type: str) -> List[Dict[str, Any]]:
        """
        Get all items of a specific type
        
        Args:
            data_type: Type of data (e.g., "heroes", "units")
            
        Returns:
            List of item dictionaries
        """
        filename = f"{data_type}.json"
        
        try:
            data = self.load_data(filename)
            return data.get(data_type, [])
        except DataLoadError:
            return []
    
    def get_filtered(self, data_type: str, filter_func) -> List[Dict[str, Any]]:
        """
        Get filtered items
        
        Args:
            data_type: Type of data
            filter_func: Function that takes item dict and returns bool
            
        Returns:
            List of filtered item dictionaries
        """
        items = self.get_all(data_type)
        return [item for item in items if filter_func(item)]
    
    def reload_all(self):
        """Force reload all cached data files"""
        for filename in list(self._cache.keys()):
            self.load_data(filename, force_reload=True)
    
    def clear_cache(self):
        """Clear all cached data"""
        self._cache.clear()
        self._loaded_files.clear()
    
    def validate_references(self, data_type: str) -> List[str]:
        """
        Validate that all ID references exist
        
        Args:
            data_type: Type of data to validate
            
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        items = self.get_all(data_type)
        
        for item in items:
            item_id = item.get('id', 'unknown')
            
            # Check specialty references
            if 'specialty_id' in item:
                specialty = self.get_by_id('specialties', item['specialty_id'])
                if not specialty:
                    errors.append(f"{data_type} '{item_id}': specialty_id '{item['specialty_id']}' not found")
            
            # Check talent references
            if 'talent_id' in item:
                talent = self.get_by_id('talents', item['talent_id'])
                if not talent:
                    errors.append(f"{data_type} '{item_id}': talent_id '{item['talent_id']}' not found")
            
            # Check unit references
            if 'starting_units' in item:
                for unit_id in item['starting_units']:
                    unit = self.get_by_id('units', unit_id)
                    if not unit:
                        errors.append(f"{data_type} '{item_id}': unit '{unit_id}' not found")
            
            # Check ability references
            if 'abilities' in item:
                for ability_id in item['abilities']:
                    spell = self.get_by_id('spells', ability_id)
                    if not spell:
                        errors.append(f"{data_type} '{item_id}': ability/spell '{ability_id}' not found")
        
        return errors
    
    def get_stats(self) -> Dict[str, int]:
        """
        Get statistics about loaded data
        
        Returns:
            Dictionary with counts of each data type
        """
        stats = {}
        
        data_types = ['heroes', 'units', 'specialties', 'talents', 'spells', 'items']
        
        for data_type in data_types:
            items = self.get_all(data_type)
            stats[data_type] = len(items)
        
        return stats


# Global instance
_data_loader: Optional[DataLoader] = None


def get_data_loader(data_dir: str = "data") -> DataLoader:
    """
    Get or create global DataLoader instance
    
    Args:
        data_dir: Directory containing JSON data files
        
    Returns:
        Global DataLoader instance
    """
    global _data_loader
    
    if _data_loader is None:
        _data_loader = DataLoader(data_dir)
    
    return _data_loader


# Convenience functions
def load_hero(hero_id: str) -> Optional[Dict[str, Any]]:
    """Load hero data by ID"""
    return get_data_loader().get_by_id('heroes', hero_id)


def load_unit(unit_id: str) -> Optional[Dict[str, Any]]:
    """Load unit data by ID"""
    return get_data_loader().get_by_id('units', unit_id)


def load_specialty(specialty_id: str) -> Optional[Dict[str, Any]]:
    """Load specialty data by ID"""
    return get_data_loader().get_by_id('specialties', specialty_id)


def load_talent(talent_id: str) -> Optional[Dict[str, Any]]:
    """Load talent data by ID"""
    return get_data_loader().get_by_id('talents', talent_id)


def load_spell(spell_id: str) -> Optional[Dict[str, Any]]:
    """Load spell data by ID"""
    return get_data_loader().get_by_id('spells', spell_id)


def load_item(item_id: str) -> Optional[Dict[str, Any]]:
    """Load item data by ID"""
    return get_data_loader().get_by_id('items', item_id)


def get_all_heroes() -> List[Dict[str, Any]]:
    """Get all hero data"""
    return get_data_loader().get_all('heroes')


def get_all_units() -> List[Dict[str, Any]]:
    """Get all unit data"""
    return get_data_loader().get_all('units')


def get_all_spells() -> List[Dict[str, Any]]:
    """Get all spell data"""
    return get_data_loader().get_all('spells')
