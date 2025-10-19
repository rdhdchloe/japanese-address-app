"""
Address Components

Represents the components of a parsed Japanese address.
"""

from dataclasses import dataclass
from typing import Optional

from ..value_objects import (
    PostalCode, PrefectureName, CityName, TownArea, 
    BuildingNumber, BuildingName, RoomNumber, RawAddress
)


@dataclass(frozen=True)
class AddressComponents:
    """
    Value object representing the components of a parsed Japanese address.
    
    This is a value object because it's immutable and represents
    the structure of an address without having identity.
    """
    
    raw_address: RawAddress
    postal_code: Optional[PostalCode] = None
    prefecture: Optional[PrefectureName] = None
    city: Optional[CityName] = None
    town_area: Optional[TownArea] = None
    building_number: Optional[BuildingNumber] = None
    building_name: Optional[BuildingName] = None
    room_number: Optional[RoomNumber] = None
    
    def __post_init__(self):
        """Validate the components after initialization."""
        if not self.raw_address:
            raise ValueError("Raw address is required")
    
    @property
    def has_postal_code(self) -> bool:
        """Check if postal code is present."""
        return self.postal_code is not None
    
    @property
    def has_prefecture(self) -> bool:
        """Check if prefecture is present."""
        return self.prefecture is not None
    
    @property
    def has_city(self) -> bool:
        """Check if city is present."""
        return self.city is not None
    
    @property
    def has_town_area(self) -> bool:
        """Check if town area is present."""
        return self.town_area is not None
    
    @property
    def has_building_info(self) -> bool:
        """Check if building information is present."""
        return self.building_number is not None or self.building_name is not None
    
    @property
    def has_room_info(self) -> bool:
        """Check if room information is present."""
        return self.room_number is not None
    
    @property
    def is_complete(self) -> bool:
        """Check if the address has all basic components."""
        return (
            self.has_prefecture and 
            self.has_city and 
            self.has_building_info
        )
    
    def completeness_score(self) -> int:
        """Calculate completeness score (0-100) based on present components."""
        score = 0
        total_possible = 7
        
        if self.has_postal_code:
            score += 1
        if self.has_prefecture:
            score += 1
        if self.has_city:
            score += 1
        if self.has_town_area:
            score += 1
        if self.building_number:
            score += 1
        if self.building_name:
            score += 1
        if self.room_number:
            score += 1
        
        return int((score / total_possible) * 100)
    
    def get_administrative_hierarchy(self) -> list[str]:
        """Get the administrative hierarchy as a list."""
        hierarchy = []
        
        if self.prefecture:
            hierarchy.append(str(self.prefecture))
        if self.city:
            hierarchy.append(str(self.city))
        if self.town_area:
            hierarchy.append(str(self.town_area))
            
        return hierarchy
    
    def get_full_administrative_address(self) -> str:
        """Get the full administrative address (without building details)."""
        return "".join(self.get_administrative_hierarchy())
    
    def get_building_address(self) -> Optional[str]:
        """Get the building address part."""
        parts = []
        
        if self.building_number:
            parts.append(str(self.building_number))
        if self.building_name:
            parts.append(str(self.building_name))
        if self.room_number:
            parts.append(str(self.room_number))
            
        return " ".join(parts) if parts else None
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "raw_address": str(self.raw_address),
            "postal_code": str(self.postal_code) if self.postal_code else None,
            "prefecture": str(self.prefecture) if self.prefecture else None,
            "city": str(self.city) if self.city else None,
            "town_area": str(self.town_area) if self.town_area else None,
            "building_number": str(self.building_number) if self.building_number else None,
            "building_name": str(self.building_name) if self.building_name else None,
            "room_number": str(self.room_number) if self.room_number else None,
            "completeness_score": self.completeness_score(),
            "is_complete": self.is_complete
        }
    
    def __str__(self) -> str:
        return str(self.raw_address)
    
    @classmethod
    def from_raw_address(cls, raw_address: str) -> "AddressComponents":
        """Create AddressComponents with only raw address."""
        return cls(raw_address=RawAddress.from_string(raw_address))
