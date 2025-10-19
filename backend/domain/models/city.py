"""
City Entity

Represents a Japanese city, ward, town, or village.
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime

from ..value_objects import CityName


@dataclass
class City:
    """
    City entity representing a Japanese city, ward, town, or village.
    
    This is an entity because each city has a unique identity (ID)
    and belongs to a specific prefecture.
    """
    
    id: int
    prefecture_id: int
    code: Optional[str]  # City code if available
    name_kanji: CityName
    name_hiragana: str
    name_katakana: str
    name_romaji: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate the entity after initialization."""
        if self.id <= 0:
            raise ValueError("City ID must be positive")
        
        if self.prefecture_id <= 0:
            raise ValueError("Prefecture ID must be positive")
        
        if not self.name_hiragana or not self.name_katakana or not self.name_romaji:
            raise ValueError("All name variants must be provided")
    
    def matches_name(self, name: str) -> bool:
        """Check if the given name matches any form of this city's name."""
        name = name.strip()
        return (
            str(self.name_kanji) == name or
            self.name_hiragana == name or
            self.name_katakana == name or
            self.name_romaji.lower() == name.lower()
        )
    
    def is_ward(self) -> bool:
        """Check if this is a ward (区)."""
        return str(self.name_kanji).endswith("区")
    
    def is_city(self) -> bool:
        """Check if this is a city (市)."""
        return str(self.name_kanji).endswith("市")
    
    def is_town(self) -> bool:
        """Check if this is a town (町)."""
        return str(self.name_kanji).endswith("町")
    
    def is_village(self) -> bool:
        """Check if this is a village (村)."""
        return str(self.name_kanji).endswith("村")
    
    def get_type(self) -> str:
        """Get the type of this administrative division."""
        city_name = str(self.name_kanji)
        if city_name.endswith("市"):
            return "city"
        elif city_name.endswith("区"):
            return "ward"
        elif city_name.endswith("町"):
            return "town"
        elif city_name.endswith("村"):
            return "village"
        else:
            return "unknown"
    
    def belongs_to_prefecture(self, prefecture_id: int) -> bool:
        """Check if this city belongs to the specified prefecture."""
        return self.prefecture_id == prefecture_id
    
    def is_same_city(self, other: "City") -> bool:
        """Check if this is the same city as another."""
        return self.id == other.id or (
            self.prefecture_id == other.prefecture_id and
            str(self.name_kanji) == str(other.name_kanji)
        )
    
    def __eq__(self, other) -> bool:
        """Two cities are equal if they have the same ID."""
        if not isinstance(other, City):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID for use in sets and dictionaries."""
        return hash(self.id)
    
    def __str__(self) -> str:
        return str(self.name_kanji)
    
    def __repr__(self) -> str:
        return f"City(id={self.id}, prefecture_id={self.prefecture_id}, name='{self.name_kanji}')"
