"""Servicio de usuarios."""
from typing import Optional, List
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash


class UserService:
    """Servicio para lógica de negocio de usuarios."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_username(self, username: str) -> Optional[User]:
        return self.db.query(User).filter(User.username == username).first()

    def get_all(
        self,
        skip: int = 0,
        limit: int = None,
        company_id: int = None,
    ) -> List[User]:
        """Listar usuarios con paginación y filtro opcional por empresa."""
        if limit is None:
            limit = settings.DEFAULT_PAGE_SIZE

        query = self.db.query(User)
        if company_id is not None:
            query = query.filter(User.company_id == company_id)
        return query.offset(skip).limit(limit).all()

    def create(self, data: UserCreate) -> User:
        user = User(
            email=data.email,
            username=data.username,
            name=data.name,
            company_id=data.company_id,
            hashed_password=get_password_hash(data.password),
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user: User, data: UserUpdate) -> User:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()

    def count(self, company_id: int = None) -> int:
        """Contar usuarios."""
        query = self.db.query(User)
        if company_id is not None:
            query = query.filter(User.company_id == company_id)
        return query.count()
