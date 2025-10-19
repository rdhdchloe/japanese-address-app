"""
Address Normalization Request DTO
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AddressNormalizationRequest:
    """
    DTO for address normalization requests.
    
    This represents the data coming from the presentation layer.
    """
    
    address: str
    include_suggestions: bool = True
    include_components_breakdown: bool = True
    
    def __post_init__(self):
        """Validate the request."""
        if not self.address or not self.address.strip():
            raise ValueError("Address is required and cannot be empty")
        
        if len(self.address) > 500:  # Reasonable limit
            raise ValueError("Address is too long (max 500 characters)")
    
    @property
    def cleaned_address(self) -> str:
        """Get the cleaned address string."""
        return self.address.strip()
    
    @classmethod
    def create(
        cls, 
        address: str, 
        include_suggestions: bool = True,
        include_components_breakdown: bool = True
    ) -> "AddressNormalizationRequest":
        """Factory method to create a request."""
        return cls(
            address=address,
            include_suggestions=include_suggestions,
            include_components_breakdown=include_components_breakdown
        )
