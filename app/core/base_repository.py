import uuid
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class AbstractRepository(ABC, Generic[ModelT]):
    """Контракт доступа к данным. Слой use_case зависит от него, не от SQLAlchemy."""

    @abstractmethod
    async def create(self, instance: ModelT) -> ModelT: ...

    @abstractmethod
    async def get_by_id(self, entity_id: uuid.UUID) -> ModelT | None: ...

    @abstractmethod
    async def list(self, *, limit: int, offset: int) -> list[ModelT]: ...

    @abstractmethod
    async def count(self) -> int: ...

    @abstractmethod
    async def delete(self, instance: ModelT) -> None: ...


class SqlAlchemyRepository(AbstractRepository[ModelT], Generic[ModelT]):
    """Единственное место, где живёт работа с session. Наследники задают `model`."""

    # Подкласс задаёт конкретную модель: `model = Item`. Аннотация дженерик-типом
    # даёт mypy вывести ModelT в get_by_id/list (ClassVar нельзя — он не дружит с TypeVar).
    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, instance: ModelT) -> ModelT:
        self._session.add(instance)
        await self._session.flush()
        await self._session.refresh(instance)
        return instance

    async def get_by_id(self, entity_id: uuid.UUID) -> ModelT | None:
        return await self._session.get(self.model, entity_id)

    async def list(self, *, limit: int, offset: int) -> list[ModelT]:
        # Конвенция шаблона: у каждой модели есть UUID-колонка `id` (см. models.py).
        stmt = select(self.model).limit(limit).offset(offset).order_by(self.model.id)  # type: ignore[attr-defined]
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def count(self) -> int:
        stmt = select(func.count()).select_from(self.model)
        result = await self._session.scalar(stmt)
        return result or 0

    async def delete(self, instance: ModelT) -> None:
        await self._session.delete(instance)
        await self._session.flush()
