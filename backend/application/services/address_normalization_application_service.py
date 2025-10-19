"""
Address Normalization Application Service

This service orchestrates the domain logic and provides
the interface between the presentation layer and domain layer.
"""

import time
from typing import List, Optional

from ...domain.services import AddressNormalizationService
from ...domain.value_objects import RawAddress, NormalizationRuleType
from ..dto import (
    AddressNormalizationRequest,
    AddressNormalizationResponse,
    AddressComponentsDTO,
    AddressSuggestionDTO
)


class AddressNormalizationApplicationService:
    """
    Application service for address normalization.
    
    This service:
    1. Orchestrates domain services
    2. Converts between DTOs and domain objects
    3. Handles cross-cutting concerns (logging, timing, etc.)
    4. Provides the public interface for the application
    """
    
    def __init__(
        self,
        normalization_service: AddressNormalizationService
    ):
        self.normalization_service = normalization_service
    
    async def normalize_address(
        self, 
        request: AddressNormalizationRequest
    ) -> AddressNormalizationResponse:
        """
        Normalize a Japanese address according to professional standards.
        
        Args:
            request: The normalization request
            
        Returns:
            Normalized address response with components and suggestions
        """
        start_time = time.time()
        
        try:
            # Convert DTO to domain object
            raw_address = RawAddress.from_string(request.cleaned_address)
            if not raw_address:
                raise ValueError("Invalid address format")
            
            # Step 1: Normalize the address
            normalized_address, applied_rules = self.normalization_service.normalize_address(raw_address)
            
            # Step 2: Extract components if requested
            components_dto = None
            if request.include_components_breakdown:
                components = self.normalization_service.extract_components(normalized_address)
                components_dto = self._convert_components_to_dto(components)
            
            # Step 3: Calculate confidence score
            components = self.normalization_service.extract_components(normalized_address)
            confidence_score = self.normalization_service.calculate_confidence_score(components)
            
            # Step 4: Generate suggestions if requested
            suggestions = []
            if request.include_suggestions:
                # TODO: Implement suggestion generation
                # This would typically involve repository calls to find similar addresses
                suggestions = await self._generate_suggestions(components)
            
            # Calculate processing time
            processing_time_ms = (time.time() - start_time) * 1000
            
            # Create response
            return AddressNormalizationResponse.create(
                original_address=request.address,
                normalized_address=str(normalized_address),
                confidence_score=int(confidence_score),
                components=components_dto,
                suggestions=suggestions,
                applied_normalization_rules=[rule.value for rule in applied_rules],
                processing_time_ms=processing_time_ms
            )
            
        except Exception as e:
            # Log error (in a real application, use proper logging)
            print(f"Error normalizing address: {e}")
            
            # Return low confidence response with original address
            processing_time_ms = (time.time() - start_time) * 1000
            return AddressNormalizationResponse.create(
                original_address=request.address,
                normalized_address=request.address,
                confidence_score=0,
                components=None,
                suggestions=[],
                applied_normalization_rules=[],
                processing_time_ms=processing_time_ms
            )
    
    def _convert_components_to_dto(self, components) -> AddressComponentsDTO:
        """Convert domain AddressComponents to DTO."""
        # Import here to avoid circular imports
        from ..dto.address_components_dto import AddressComponentsDTO
        
        return AddressComponentsDTO(
            raw_address=str(components.raw_address),
            postal_code=str(components.postal_code) if components.postal_code else None,
            prefecture=str(components.prefecture) if components.prefecture else None,
            city=str(components.city) if components.city else None,
            town_area=str(components.town_area) if components.town_area else None,
            building_number=str(components.building_number) if components.building_number else None,
            building_name=str(components.building_name) if components.building_name else None,
            room_number=str(components.room_number) if components.room_number else None,
            completeness_score=components.completeness_score(),
            is_complete=components.is_complete
        )
    
    async def _generate_suggestions(self, components) -> List[AddressSuggestionDTO]:
        """Generate address suggestions based on components."""
        # This is a simplified implementation
        # In a real application, this would involve repository calls
        # to find similar addresses, postal code matches, etc.
        
        suggestions = []
        
        # Example suggestion based on postal code
        if components.has_postal_code:
            suggestions.append(
                AddressSuggestionDTO(
                    suggestion_type="postal_code_match",
                    suggested_address=str(components.get_full_administrative_address()),
                    confidence_score=85,
                    description="Based on postal code match"
                )
            )
        
        # Example suggestion based on prefecture
        if components.has_prefecture and not components.has_city:
            suggestions.append(
                AddressSuggestionDTO(
                    suggestion_type="prefecture_completion",
                    suggested_address=f"{components.prefecture}[市区町村名]",
                    confidence_score=60,
                    description="Consider adding city/ward name"
                )
            )
        
        return suggestions
    
    async def get_address_suggestions(
        self, 
        partial_address: str, 
        max_suggestions: int = 5
    ) -> List[AddressSuggestionDTO]:
        """
        Get address suggestions for partial input.
        
        Args:
            partial_address: Partial address input
            max_suggestions: Maximum number of suggestions to return
            
        Returns:
            List of address suggestions
        """
        # This would typically involve repository calls to search
        # for matching addresses in the database
        
        suggestions = []
        
        # Simple example implementation
        if len(partial_address) >= 2:
            # In a real implementation, this would query the database
            # for matching prefectures, cities, postal codes, etc.
            suggestions.append(
                AddressSuggestionDTO(
                    suggestion_type="autocomplete",
                    suggested_address=f"{partial_address}[補完候補]",
                    confidence_score=70,
                    description="Autocomplete suggestion"
                )
            )
        
        return suggestions[:max_suggestions]
    
    async def validate_postal_code(self, postal_code: str) -> bool:
        """
        Validate if a postal code exists in the database.
        
        Args:
            postal_code: Postal code to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            from ...domain.value_objects import PostalCode
            postal_code_obj = PostalCode.from_string(postal_code)
            
            if not postal_code_obj:
                return False
            
            # In a real implementation, this would check against the database
            # using a repository
            return True
            
        except Exception:
            return False
