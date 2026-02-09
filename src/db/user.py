from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.types import String
from typing import Optional, List
from enum import Enum
from sqlalchemy import Enum as SAEnum
from datetime import datetime
from utils.globals import UserRole
import uuid

class ProviderEnum(Enum):
    GOOGLE = "GOOGLE"
    CREDENTIALS = "CREDENTIALS"

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )

    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now()))
    organizationId: str= Field(nullable=True)
    email: str = Field(sa_column=Column(String, unique=True, index=True, nullable=False))
    password: Optional[str] = Field(exclude=True)
    role: UserRole = Field(sa_column=Column(SAEnum(UserRole, name="user_role_enum"),nullable=False, default=UserRole.ADMIN))
    firstname: str = Field(default="")
    lastname: str = Field(default="")
    image: Optional[str] = Field(default="")
    provider: ProviderEnum = Field(sa_column=Column(SAEnum(ProviderEnum, name="provider_enum"), nullable=False, default=ProviderEnum.CREDENTIALS))
    refreshToken: Optional[str] = Field(exclude=True)
    status: int = Field(default=1)

    def __repr__(self):
        return f"<User {self.email}>"