"""
Domain Repository Interfaces

Contains abstract repository interfaces that define contracts
for data access without implementation details.
"""

from .prefecture_repository import PrefectureRepository
from .city_repository import CityRepository
from .postal_code_repository import PostalCodeRepository
from .normalization_rule_repository import NormalizationRuleRepository
from .address_normalization_log_repository import AddressNormalizationLogRepository

__all__ = [
    "PrefectureRepository",
    "CityRepository", 
    "PostalCodeRepository",
    "NormalizationRuleRepository",
    "AddressNormalizationLogRepository"
]
