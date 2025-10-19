"""
Address Suggestion DTO
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AddressSuggestionDTO:
    """
    DTO for address suggestions.
    
    This represents a suggested address correction or completion.
    """
    
    suggestion_type: str  # e.g., "postal_code_match", "autocomplete", etc.
    suggested_address: str
    confidence_score: int
    description: Optional[str] = None
    postal_code: Optional[str] = None
    metadata: Optional[dict] = None
    
    def __post_init__(self):
        """Initialize default values."""
        if self.metadata is None:
            object.__setattr__(self, 'metadata', {})
    
    @property
    def is_high_confidence(self) -> bool:
        """Check if this is a high confidence suggestion."""
        return self.confidence_score >= 80
    
    @property
    def is_medium_confidence(self) -> bool:
        """Check if this is a medium confidence suggestion."""
        return 60 <= self.confidence_score < 80
    
    @property
    def is_low_confidence(self) -> bool:
        """Check if this is a low confidence suggestion."""
        return self.confidence_score < 60
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "suggestion_type": self.suggestion_type,
            "suggested_address": self.suggested_address,
            "confidence_score": self.confidence_score,
            "description": self.description,
            "postal_code": self.postal_code,
            "metadata": self.metadata,
            "confidence_level": (
                "high" if self.is_high_confidence else
                "medium" if self.is_medium_confidence else
                "low"
            )
        }
    
    @classmethod
    def create(
        cls,
        suggestion_type: str,
        suggested_address: str,
        confidence_score: int,
        description: Optional[str] = None,
        postal_code: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> "AddressSuggestionDTO":
        """Factory method to create a suggestion."""
        return cls(
            suggestion_type=suggestion_type,
            suggested_address=suggested_address,
            confidence_score=confidence_score,
            description=description,
            postal_code=postal_code,
            metadata=metadata or {}
        )
