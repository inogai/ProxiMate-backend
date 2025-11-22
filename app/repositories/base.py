"""Base repository class with common database operations."""

from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from uuid import UUID

from sqlmodel import SQLModel, Session, select, func

ModelType = TypeVar("ModelType", bound=SQLModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=SQLModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=SQLModel)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Base repository with common CRUD operations."""

    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session

    def get(self, id: Union[int, str, UUID]) -> Optional[ModelType]:
        """Get a single record by ID."""
        statement = select(self.model).where(getattr(self.model, "id") == id)
        result = self.session.exec(statement).first()
        return result

    def get_multi(
        self, *, skip: int = 0, limit: int = 100, order_by: Optional[str] = None
    ) -> List[ModelType]:
        """Get multiple records with pagination."""
        statement = select(self.model)

        if order_by:
            if order_by.startswith("-"):
                field_name = order_by[1:]
                statement = statement.order_by(getattr(self.model, field_name).desc())
            else:
                statement = statement.order_by(getattr(self.model, order_by))

        statement = statement.offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    def create(self, *, obj_in: CreateSchemaType) -> ModelType:
        """Create a new record."""
        obj_data = obj_in.model_dump()
        db_obj = self.model(**obj_data)
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)
        return db_obj

    def update(
        self, *, db_obj: ModelType, obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """Update an existing record."""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)
        return db_obj

    def delete(self, *, id: Union[int, str, UUID]) -> Optional[ModelType]:
        """Delete a record by ID."""
        obj = self.get(id)
        if obj:
            self.session.delete(obj)
            self.session.commit()
        return obj

    def count(self) -> int:
        """Count all records."""
        statement = select(func.count(getattr(self.model, "id")))
        result = self.session.exec(statement).one()
        return result

    def exists(self, *, id: Union[int, str, UUID]) -> bool:
        """Check if a record exists by ID."""
        statement = select(func.count(getattr(self.model, "id"))).where(
            getattr(self.model, "id") == id
        )
        result = self.session.exec(statement).one()
        return result > 0
