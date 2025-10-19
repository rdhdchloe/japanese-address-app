"""
Domain Value Objects

This module contains value objects that represent domain concepts
with specific validation rules and invariants.
"""

from .address import (
    PostalCode,
    PrefectureName,
    CityName,
    TownArea,
    BuildingNumber,
    BuildingName,
    RoomNumber,
    RawAddress,
    NormalizedAddress
)
from .geography import (
    PrefectureCode,
    Coordinates,
    GeographicRegion
)
from .normalization import (
    ConfidenceScore,
    NormalizationRuleType,
    RulePriority
)

__all__ = [
    # Address value objects
    "PostalCode",
    "PrefectureName", 
    "CityName",
    "TownArea",
    "BuildingNumber",
    "BuildingName", 
    "RoomNumber",
    "RawAddress",
    "NormalizedAddress",
    
    # Geography value objects
    "PrefectureCode",
    "Coordinates",
    "GeographicRegion",
    
    # Normalization value objects
    "ConfidenceScore",
    "NormalizationRuleType",
    "RulePriority"
]
