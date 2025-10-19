"""
Address Normalization Response DTO
"""

from dataclasses import dataclass
from typing import List, Optional

from .address_components_dto import AddressComponentsDTO
from .address_suggestion_dto import AddressSuggestionDTO


@dataclass(frozen=True)
class AddressNormalizationResponse:
    """
    DTO for address normalization responses.
    
    This represents the data being sent to the presentation layer.
    """
    
    original_address: str
    normalized_address: str
    confidence_score: int
    components: Optional[AddressComponentsDTO] = None
    suggestions: List[AddressSuggestionDTO] = None
    applied_normalization_rules: List[str] = None
    processing_time_ms: Optional[float] = None
    
    def __post_init__(self):
        """Initialize default values."""
        if self.suggestions is None:
            object.__setattr__(self, 'suggestions', [])
        if self.applied_normalization_rules is None:
            object.__setattr__(self, 'applied_normalization_rules', [])
    
    @property
    def is_high_confidence(self) -> bool:
        """Check if this is a high confidence result."""
        return self.confidence_score >= 80
    
    @property
    def is_medium_confidence(self) -> bool:
        """Check if this is a medium confidence result."""
        return 60 <= self.confidence_score < 80
    
    @property
    def is_low_confidence(self) -> bool:
        """Check if this is a low confidence result."""
        return self.confidence_score < 60
    
    @property
    def has_suggestions(self) -> bool:
        """Check if there are suggestions available."""
        return bool(self.suggestions)
    
    @property
    def normalization_applied(self) -> bool:
        """Check if any normalization rules were applied."""
        return self.original_address != self.normalized_address
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "original_address": self.original_address,
            "normalized_address": self.normalized_address,
            "confidence_score": self.confidence_score,
            "components": self.components.to_dict() if self.components else None,
            "suggestions": [s.to_dict() for s in self.suggestions],
            "applied_normalization_rules": self.applied_normalization_rules,
            "processing_time_ms": self.processing_time_ms,
            "metadata": {
                "is_high_confidence": self.is_high_confidence,
                "is_medium_confidence": self.is_medium_confidence,
                "is_low_confidence": self.is_low_confidence,
                "has_suggestions": self.has_suggestions,
                "normalization_applied": self.normalization_applied
            }
        }
    
    @classmethod
    def create(
        cls,
        original_address: str,
        normalized_address: str,
        confidence_score: int,
        components: Optional[AddressComponentsDTO] = None,
        suggestions: List[AddressSuggestionDTO] = None,
        applied_normalization_rules: List[str] = None,
        processing_time_ms: Optional[float] = None
    ) -> "AddressNormalizationResponse":
        """Factory method to create a response."""
        return cls(
            original_address=original_address,
            normalized_address=normalized_address,
            confidence_score=confidence_score,
            components=components,
            suggestions=suggestions or [],
            applied_normalization_rules=applied_normalization_rules or [],
            processing_time_ms=processing_time_ms
        )
