"""
Address Components DTO
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AddressComponentsDTO:
    """
    DTO for address components.
    
    This represents the parsed components of an address
    in a format suitable for the presentation layer.
    """
    
    raw_address: str
    postal_code: Optional[str] = None
    prefecture: Optional[str] = None
    city: Optional[str] = None
    town_area: Optional[str] = None
    building_number: Optional[str] = None
    building_name: Optional[str] = None
    room_number: Optional[str] = None
    completeness_score: int = 0
    is_complete: bool = False
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "raw_address": self.raw_address,
            "postal_code": self.postal_code,
            "prefecture": self.prefecture,
            "city": self.city,
            "town_area": self.town_area,
            "building_number": self.building_number,
            "building_name": self.building_name,
            "room_number": self.room_number,
            "completeness_score": self.completeness_score,
            "is_complete": self.is_complete,
            "has_postal_code": self.postal_code is not None,
            "has_prefecture": self.prefecture is not None,
            "has_city": self.city is not None,
            "has_building_info": self.building_number is not None or self.building_name is not None
        }
