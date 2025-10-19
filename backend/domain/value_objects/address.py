"""
Address Value Objects

Contains value objects related to Japanese addresses with proper validation.
"""

import re
from dataclasses import dataclass
from typing import Optional, Union
from abc import ABC, abstractmethod


class AddressValueObject(ABC):
    """Base class for address value objects with validation."""
    
    @abstractmethod
    def is_valid(self) -> bool:
        """Check if the value object is valid."""
        pass
    
    @abstractmethod
    def __str__(self) -> str:
        """String representation of the value object."""
        pass


@dataclass(frozen=True)
class PostalCode(AddressValueObject):
    """Japanese postal code (7 digits)."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid postal code: {self.value}")
    
    def is_valid(self) -> bool:
        """Validate Japanese postal code format (7 digits)."""
        if not self.value:
            return False
        
        # Remove hyphens and validate format
        clean_value = self.value.replace("-", "")
        return bool(re.match(r"^\d{7}$", clean_value))
    
    def formatted(self) -> str:
        """Return formatted postal code with hyphen (123-4567)."""
        clean_value = self.value.replace("-", "")
        if len(clean_value) == 7:
            return f"{clean_value[:3]}-{clean_value[3:]}"
        return self.value
    
    def __str__(self) -> str:
        return self.formatted()
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["PostalCode"]:
        """Create PostalCode from string, return None if invalid."""
        if not value:
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class PrefectureName(AddressValueObject):
    """Japanese prefecture name with validation."""
    
    value: str
    
    # Valid prefecture names
    VALID_PREFECTURES = {
        "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県",
        "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県",
        "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県",
        "静岡県", "愛知県", "三重県", "滋賀県", "京都府", "大阪府", "兵庫県",
        "奈良県", "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県",
        "徳島県", "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県",
        "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県"
    }
    
    # Abbreviations mapping
    ABBREVIATION_MAP = {
        "東京": "東京都",
        "大阪": "大阪府", 
        "京都": "京都府"
    }
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid prefecture name: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if prefecture name is valid."""
        return (self.value in self.VALID_PREFECTURES or 
                self.value in self.ABBREVIATION_MAP)
    
    def canonical_form(self) -> str:
        """Return canonical form (with proper suffix)."""
        if self.value in self.ABBREVIATION_MAP:
            return self.ABBREVIATION_MAP[self.value]
        return self.value
    
    def __str__(self) -> str:
        return self.canonical_form()
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["PrefectureName"]:
        """Create PrefectureName from string, return None if invalid."""
        if not value:
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class CityName(AddressValueObject):
    """Japanese city/ward/town/village name."""
    
    value: str
    
    # Valid suffixes for cities/wards
    VALID_SUFFIXES = {"市", "区", "町", "村"}
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid city name: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if city name has valid format."""
        if not self.value or len(self.value) < 2:
            return False
        
        # Check if it ends with a valid suffix
        return any(self.value.endswith(suffix) for suffix in self.VALID_SUFFIXES)
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["CityName"]:
        """Create CityName from string, return None if invalid."""
        if not value:
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class TownArea(AddressValueObject):
    """Town/area name within a city."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid town area: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if town area is valid."""
        return bool(self.value and len(self.value.strip()) > 0)
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["TownArea"]:
        """Create TownArea from string, return None if invalid."""
        if not value or not value.strip():
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class BuildingNumber(AddressValueObject):
    """Building number (番地)."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid building number: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if building number has valid format."""
        if not self.value:
            return False
        
        # Allow various formats: 1-2-3, 1番2号, 1丁目2番3号, etc.
        patterns = [
            r"^\d+(-\d+)*$",  # 1-2-3
            r"^\d+(丁目)?\d*(番)?\d*(号)?$",  # 1丁目2番3号
            r"^\d+(の\d+)*$",  # 1の2の3
        ]
        
        return any(re.match(pattern, self.value) for pattern in patterns)
    
    def normalized_form(self) -> str:
        """Return normalized form (dash-separated)."""
        # Convert various formats to dash-separated form
        normalized = self.value
        
        # Convert 丁目番号 format
        normalized = re.sub(r"(\d+)丁目(\d+)番(\d+)号", r"\1-\2-\3", normalized)
        normalized = re.sub(r"(\d+)番(\d+)号", r"\1-\2", normalized)
        normalized = re.sub(r"(\d+)の(\d+)", r"\1-\2", normalized)
        
        return normalized
    
    def __str__(self) -> str:
        return self.normalized_form()
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["BuildingNumber"]:
        """Create BuildingNumber from string, return None if invalid."""
        if not value:
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class BuildingName(AddressValueObject):
    """Building name (ビル名, マンション名, etc.)."""
    
    value: str
    
    # Common building name suffixes
    BUILDING_SUFFIXES = {
        "ビル", "マンション", "アパート", "ハイツ", "コーポ", "ハイム",
        "タワー", "プラザ", "センター", "会館", "ホール", "館", "荘"
    }
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid building name: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if building name is valid."""
        return bool(self.value and len(self.value.strip()) > 0)
    
    def is_likely_building_name(self) -> bool:
        """Check if this is likely a building name based on suffixes."""
        return any(suffix in self.value for suffix in self.BUILDING_SUFFIXES)
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["BuildingName"]:
        """Create BuildingName from string, return None if invalid."""
        if not value or not value.strip():
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class RoomNumber(AddressValueObject):
    """Room number (部屋番号)."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid room number: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if room number has valid format."""
        if not self.value:
            return False
        
        # Allow various formats: 501, 501号室, Room501, etc.
        patterns = [
            r"^\d+$",  # Simple number
            r"^\d+号室?$",  # 501号室
            r"^Room\d+$",  # Room501
            r"^No\.?\d+$",  # No.501
        ]
        
        return any(re.match(pattern, self.value, re.IGNORECASE) for pattern in patterns)
    
    def normalized_form(self) -> str:
        """Return normalized room number (just the number)."""
        # Extract just the number part
        match = re.search(r"\d+", self.value)
        return match.group() if match else self.value
    
    def __str__(self) -> str:
        return self.normalized_form()
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["RoomNumber"]:
        """Create RoomNumber from string, return None if invalid."""
        if not value:
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class RawAddress(AddressValueObject):
    """Raw, unprocessed address string."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid raw address: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if raw address is valid (non-empty)."""
        return bool(self.value and len(self.value.strip()) > 0)
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["RawAddress"]:
        """Create RawAddress from string, return None if invalid."""
        if not value or not value.strip():
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None


@dataclass(frozen=True)
class NormalizedAddress(AddressValueObject):
    """Normalized address string."""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid normalized address: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if normalized address is valid (non-empty)."""
        return bool(self.value and len(self.value.strip()) > 0)
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def from_string(cls, value: Optional[str]) -> Optional["NormalizedAddress"]:
        """Create NormalizedAddress from string, return None if invalid."""
        if not value or not value.strip():
            return None
        try:
            return cls(value.strip())
        except ValueError:
            return None
