"""
Geography Value Objects

Contains value objects related to geographical concepts.
"""

import re
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class GeographicRegion(Enum):
    """Japanese geographic regions."""
    
    HOKKAIDO = "hokkaido"
    TOHOKU = "tohoku"
    KANTO = "kanto"
    CHUBU = "chubu"
    KANSAI = "kansai"
    CHUGOKU = "chugoku"
    SHIKOKU = "shikoku"
    KYUSHU = "kyushu"
    OKINAWA = "okinawa"
    
    @classmethod
    def from_prefecture_code(cls, code: str) -> Optional["GeographicRegion"]:
        """Determine region from prefecture code."""
        try:
            code_int = int(code)
        except (ValueError, TypeError):
            return None
        
        region_map = {
            range(1, 2): cls.HOKKAIDO,     # 01
            range(2, 8): cls.TOHOKU,       # 02-07
            range(8, 15): cls.KANTO,       # 08-14
            range(15, 24): cls.CHUBU,      # 15-23
            range(24, 31): cls.KANSAI,     # 24-30
            range(31, 36): cls.CHUGOKU,    # 31-35
            range(36, 40): cls.SHIKOKU,    # 36-39
            range(40, 47): cls.KYUSHU,     # 40-46
            range(47, 48): cls.OKINAWA,    # 47
        }
        
        for code_range, region in region_map.items():
            if code_int in code_range:
                return region
        
        return None


@dataclass(frozen=True)
class PrefectureCode:
    """Japanese prefecture code (JIS X 0401)."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid prefecture code: {self.value}")
    
    def is_valid(self) -> bool:
        """Validate prefecture code (01-47)."""
        if not self.value:
            return False
        
        # Check format and range
        if not re.match(r"^(0[1-9]|[1-4][0-9]|47)$", self.value):
            return False
        
        try:
            code_int = int(self.value)
            return 1 <= code_int <= 47
        except ValueError:
            return False
    
    def to_int(self) -> int:
        """Convert to integer."""
        return int(self.value)
    
    def get_region(self) -> Optional[GeographicRegion]:
        """Get the geographic region for this prefecture."""
        return GeographicRegion.from_prefecture_code(self.value)
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["PrefectureCode"]:
        """Create PrefectureCode from string, return None if invalid."""
        if not value:
            return None
        try:
            # Ensure 2-digit format
            if value.isdigit():
                code_int = int(value)
                if 1 <= code_int <= 47:
                    return cls(f"{code_int:02d}")
            return cls(value.strip())
        except ValueError:
            return None
    
    @classmethod
    def from_int(cls, value: int) -> Optional["PrefectureCode"]:
        """Create PrefectureCode from integer."""
        if 1 <= value <= 47:
            return cls(f"{value:02d}")
        return None


@dataclass(frozen=True)
class Coordinates:
    """Geographic coordinates (latitude, longitude)."""
    
    latitude: float
    longitude: float
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid coordinates: ({self.latitude}, {self.longitude})")
    
    def is_valid(self) -> bool:
        """Validate coordinates are within valid ranges."""
        # Valid ranges for Japan
        lat_valid = 24.0 <= self.latitude <= 46.0  # Approximate bounds for Japan
        lon_valid = 123.0 <= self.longitude <= 146.0
        
        return lat_valid and lon_valid
    
    def distance_to(self, other: "Coordinates") -> float:
        """Calculate distance to another coordinate (Haversine formula)."""
        import math
        
        # Convert to radians
        lat1, lon1 = math.radians(self.latitude), math.radians(self.longitude)
        lat2, lon2 = math.radians(other.latitude), math.radians(other.longitude)
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in kilometers
        r = 6371
        return c * r
    
    def __str__(self) -> str:
        return f"({self.latitude:.6f}, {self.longitude:.6f})"
    
    @classmethod
    def from_strings(cls, lat_str: str, lon_str: str) -> Optional["Coordinates"]:
        """Create Coordinates from string representations."""
        try:
            lat = float(lat_str)
            lon = float(lon_str)
            return cls(lat, lon)
        except (ValueError, TypeError):
            return None
