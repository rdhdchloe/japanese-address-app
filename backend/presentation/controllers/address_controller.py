"""
Address Controller

Handles HTTP requests for address normalization operations.
This is the presentation layer that interfaces with the application services.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, validator
from typing import List, Optional

from ...application.services.address_normalization_application_service import (
    AddressNormalizationApplicationService
)
from ...application.dto import (
    AddressNormalizationRequest,
    AddressNormalizationResponse
)
from ...domain.services import AddressNormalizationService


# Pydantic models for API requests/responses
class AddressNormalizationAPIRequest(BaseModel):
    """API model for address normalization requests."""
    address: str
    include_suggestions: bool = True
    include_components_breakdown: bool = True
    
    @validator('address')
    def address_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Address cannot be empty')
        return v.strip()
    
    @validator('address')
    def address_length_limit(cls, v):
        if len(v) > 500:
            raise ValueError('Address is too long (max 500 characters)')
        return v


class AddressNormalizationAPIResponse(BaseModel):
    """API model for address normalization responses."""
    original_address: str
    normalized_address: str
    confidence_score: int
    components: Optional[dict] = None
    suggestions: List[dict] = []
    applied_normalization_rules: List[str] = []
    processing_time_ms: Optional[float] = None
    metadata: Optional[dict] = None


class AddressSuggestionAPIResponse(BaseModel):
    """API model for address suggestions."""
    suggestions: List[dict]


# Dependency injection
def get_address_normalization_service() -> AddressNormalizationApplicationService:
    """Dependency injection for address normalization service."""
    # In a real application, this would be configured with proper DI container
    domain_service = AddressNormalizationService()
    return AddressNormalizationApplicationService(domain_service)


# Router
router = APIRouter(prefix="/api/v1/addresses", tags=["addresses"])


@router.post(
    "/normalize",
    response_model=AddressNormalizationAPIResponse,
    summary="Normalize Japanese Address",
    description="""
    Normalize a Japanese address according to professional standards.
    
    This endpoint:
    - Standardizes character width (full-width to half-width)
    - Normalizes kanji variants and symbols
    - Extracts address components
    - Provides confidence scoring
    - Generates suggestions for improvement
    """
)
async def normalize_address(
    request: AddressNormalizationAPIRequest,
    service: AddressNormalizationApplicationService = Depends(get_address_normalization_service)
) -> AddressNormalizationAPIResponse:
    """
    Normalize a Japanese address.
    
    Args:
        request: Address normalization request
        service: Injected application service
        
    Returns:
        Normalized address with components and suggestions
        
    Raises:
        HTTPException: If normalization fails
    """
    try:
        # Convert API model to application DTO
        app_request = AddressNormalizationRequest.create(
            address=request.address,
            include_suggestions=request.include_suggestions,
            include_components_breakdown=request.include_components_breakdown
        )
        
        # Call application service
        response = await service.normalize_address(app_request)
        
        # Convert response to API model
        return AddressNormalizationAPIResponse(
            original_address=response.original_address,
            normalized_address=response.normalized_address,
            confidence_score=response.confidence_score,
            components=response.components.to_dict() if response.components else None,
            suggestions=[s.to_dict() for s in response.suggestions],
            applied_normalization_rules=response.applied_normalization_rules,
            processing_time_ms=response.processing_time_ms,
            metadata={
                "is_high_confidence": response.is_high_confidence,
                "is_medium_confidence": response.is_medium_confidence,
                "is_low_confidence": response.is_low_confidence,
                "has_suggestions": response.has_suggestions,
                "normalization_applied": response.normalization_applied
            }
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during address normalization")


@router.get(
    "/suggestions",
    response_model=AddressSuggestionAPIResponse,
    summary="Get Address Suggestions",
    description="""
    Get address suggestions for partial input (autocomplete functionality).
    
    This endpoint provides intelligent suggestions based on:
    - Partial address input
    - Prefecture/city matching
    - Postal code patterns
    """
)
async def get_address_suggestions(
    q: str,
    max_suggestions: int = 5,
    service: AddressNormalizationApplicationService = Depends(get_address_normalization_service)
) -> AddressSuggestionAPIResponse:
    """
    Get address suggestions for partial input.
    
    Args:
        q: Partial address query
        max_suggestions: Maximum number of suggestions to return
        service: Injected application service
        
    Returns:
        List of address suggestions
    """
    try:
        if not q or len(q.strip()) < 2:
            return AddressSuggestionAPIResponse(suggestions=[])
        
        suggestions = await service.get_address_suggestions(q.strip(), max_suggestions)
        
        return AddressSuggestionAPIResponse(
            suggestions=[s.to_dict() for s in suggestions]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during suggestion generation")


@router.get(
    "/validate/postal-code/{postal_code}",
    summary="Validate Postal Code",
    description="Validate if a Japanese postal code exists in the database."
)
async def validate_postal_code(
    postal_code: str,
    service: AddressNormalizationApplicationService = Depends(get_address_normalization_service)
) -> dict:
    """
    Validate a Japanese postal code.
    
    Args:
        postal_code: Postal code to validate
        service: Injected application service
        
    Returns:
        Validation result
    """
    try:
        is_valid = await service.validate_postal_code(postal_code)
        
        return {
            "postal_code": postal_code,
            "is_valid": is_valid,
            "format_valid": len(postal_code.replace("-", "")) == 7 and postal_code.replace("-", "").isdigit()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during postal code validation")


@router.get(
    "/health",
    summary="Health Check",
    description="Check if the address normalization service is healthy."
)
async def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "address-normalization",
        "version": "1.0.0"
    }
