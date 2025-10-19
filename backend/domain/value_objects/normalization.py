"""
Normalization Value Objects

Contains value objects related to address normalization.
"""

from dataclasses import dataclass
from typing import Optional
from enum import Enum


class NormalizationRuleType(Enum):
    """Types of normalization rules."""
    
    CHARACTER_WIDTH = "character_width"
    NUMBER_FORMAT = "number_format"
    KANJI_VARIANT = "kanji_variant"
    KATAKANA_VARIANT = "katakana_variant"
    SYMBOL_NORMALIZATION = "symbol_normalization"
    ABBREVIATION = "abbreviation"
    FORMAT_STANDARDIZATION = "format_standardization"
    CUSTOM = "custom"
    
    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class ConfidenceScore:
    """Confidence score for address normalization (0-100)."""
    
    value: int
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid confidence score: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if confidence score is valid (0-100)."""
        return isinstance(self.value, int) and 0 <= self.value <= 100
    
    def is_high_confidence(self) -> bool:
        """Check if this is a high confidence score (>=80)."""
        return self.value >= 80
    
    def is_medium_confidence(self) -> bool:
        """Check if this is a medium confidence score (60-79)."""
        return 60 <= self.value < 80
    
    def is_low_confidence(self) -> bool:
        """Check if this is a low confidence score (<60)."""
        return self.value < 60
    
    def to_percentage(self) -> str:
        """Return as percentage string."""
        return f"{self.value}%"
    
    def __str__(self) -> str:
        return self.to_percentage()
    
    def __int__(self) -> int:
        return self.value
    
    @classmethod
    def from_int(cls, value: int) -> Optional["ConfidenceScore"]:
        """Create ConfidenceScore from integer, return None if invalid."""
        try:
            return cls(value)
        except ValueError:
            return None
    
    @classmethod
    def zero(cls) -> "ConfidenceScore":
        """Create a zero confidence score."""
        return cls(0)
    
    @classmethod
    def perfect(cls) -> "ConfidenceScore":
        """Create a perfect confidence score."""
        return cls(100)


@dataclass(frozen=True)
class RulePriority:
    """Priority level for normalization rules."""
    
    value: int
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid rule priority: {self.value}")
    
    def is_valid(self) -> bool:
        """Check if rule priority is valid (0-100)."""
        return isinstance(self.value, int) and 0 <= self.value <= 100
    
    def is_high_priority(self) -> bool:
        """Check if this is high priority (>=80)."""
        return self.value >= 80
    
    def is_medium_priority(self) -> bool:
        """Check if this is medium priority (40-79)."""
        return 40 <= self.value < 80
    
    def is_low_priority(self) -> bool:
        """Check if this is low priority (<40)."""
        return self.value < 40
    
    def __str__(self) -> str:
        return str(self.value)
    
    def __int__(self) -> int:
        return self.value
    
    def __lt__(self, other: "RulePriority") -> bool:
        return self.value < other.value
    
    def __le__(self, other: "RulePriority") -> bool:
        return self.value <= other.value
    
    def __gt__(self, other: "RulePriority") -> bool:
        return self.value > other.value
    
    def __ge__(self, other: "RulePriority") -> bool:
        return self.value >= other.value
    
    @classmethod
    def from_int(cls, value: int) -> Optional["RulePriority"]:
        """Create RulePriority from integer, return None if invalid."""
        try:
            return cls(value)
        except ValueError:
            return None
    
    @classmethod
    def highest(cls) -> "RulePriority":
        """Create highest priority."""
        return cls(100)
    
    @classmethod
    def lowest(cls) -> "RulePriority":
        """Create lowest priority."""
        return cls(0)
    
    @classmethod
    def default(cls) -> "RulePriority":
        """Create default priority."""
        return cls(50)
