"""
Prefecture Repository Interface

Defines the contract for prefecture data access operations.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from ..models.prefecture import Prefecture
from ..value_objects import PrefectureCode, PrefectureName


class PrefectureRepository(ABC):
    """
    Abstract repository for prefecture data access.
    
    This interface defines the contract that infrastructure
    implementations must follow.
    """
    
    @abstractmethod
    async def get_by_id(self, prefecture_id: int) -> Optional[Prefecture]:
        """Get prefecture by ID."""
        pass
    
    @abstractmethod
    async def get_by_code(self, code: PrefectureCode) -> Optional[Prefecture]:
        """Get prefecture by code."""
        pass
    
    @abstractmethod
    async def get_by_name(self, name: PrefectureName) -> Optional[Prefecture]:
        """Get prefecture by name (any form)."""
        pass
    
    @abstractmethod
    async def find_by_name_pattern(self, pattern: str) -> List[Prefecture]:
        """Find prefectures matching name pattern."""
        pass
    
    @abstractmethod
    async def get_all(self) -> List[Prefecture]:
        """Get all prefectures ordered by code."""
        pass
    
    @abstractmethod
    async def save(self, prefecture: Prefecture) -> Prefecture:
        """Save prefecture (create or update)."""
        pass
    
    @abstractmethod
    async def delete(self, prefecture_id: int) -> bool:
        """Delete prefecture by ID."""
        pass
    
    @abstractmethod
    async def exists_by_code(self, code: PrefectureCode) -> bool:
        """Check if prefecture exists with given code."""
        pass
    
    @abstractmethod
    async def count(self) -> int:
        """Get total count of prefectures."""
        pass
