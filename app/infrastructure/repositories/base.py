from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

Entity = TypeVar("Entity")
Model = TypeVar("Model")


class BaseRepository(ABC, Generic[Entity, Model]):
    """Abstract base repository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    @abstractmethod
    async def get_by_id(self, entity_id: UUID) -> Optional[Entity]:
        """Get entity by ID."""
        pass
    
    @abstractmethod
    async def get_all(self) -> List[Entity]:
        """Get all entities."""
        pass
    
    @abstractmethod
    async def save(self, entity: Entity) -> Entity:
        """Save entity."""
        pass
    
    @abstractmethod
    async def delete(self, entity_id: UUID) -> None:
        """Delete entity by ID."""
        pass