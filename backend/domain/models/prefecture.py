"""
Prefecture Entity

Represents a Japanese prefecture with all its properties and behavior.
"""

from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime

from ..value_objects import PrefectureName, PrefectureCode, GeographicRegion


@dataclass
class Prefecture:
    """
    Prefecture entity representing a Japanese prefecture.
    
    This is an entity because each prefecture has a unique identity (ID)
    and mutable properties.
    """
    
    id: int
    code: PrefectureCode
    name_kanji: PrefectureName
    name_hiragana: str
    name_katakana: str
    name_romaji: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate the entity after initialization."""
        if self.id <= 0:
            raise ValueError("Prefecture ID must be positive")
        
        if not self.name_hiragana or not self.name_katakana or not self.name_romaji:
            raise ValueError("All name variants must be provided")
    
    @property
    def region(self) -> Optional[GeographicRegion]:
        """Get the geographic region of this prefecture."""
        return self.code.get_region()
    
    def matches_name(self, name: str) -> bool:
        """Check if the given name matches any form of this prefecture's name."""
        name = name.strip()
        return (
            str(self.name_kanji) == name or
            self.name_hiragana == name or
            self.name_katakana == name or
            self.name_romaji.lower() == name.lower()
        )
    
    def is_same_prefecture(self, other: "Prefecture") -> bool:
        """Check if this is the same prefecture as another."""
        return self.id == other.id or self.code == other.code
    
    def __eq__(self, other) -> bool:
        """Two prefectures are equal if they have the same ID."""
        if not isinstance(other, Prefecture):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID for use in sets and dictionaries."""
        return hash(self.id)
    
    def __str__(self) -> str:
        return str(self.name_kanji)
    
    def __repr__(self) -> str:
        return f"Prefecture(id={self.id}, code='{self.code}', name='{self.name_kanji}')"
