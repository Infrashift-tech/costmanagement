from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.types import String
from typing import Optional, List
from enum import Enum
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
    role: str = Column(pg.ENUM(UserRole), default=UserRole.ADMIN)
    firstname: str = Field(default="")
    lastname: str = Field(default="")
    image: Optional[str] = Field(default="")
    provider: ProviderEnum = Field(sa_column=Column(pg.ENUM(ProviderEnum)))
    refreshToken: Optional[str] = Field(exclude=True)
    status: int = Field(default=1)
    otp: Optional[str] = Field(default=None)
    otp_expiry: Optional[datetime] = Field(sa_column=Column(pg.TIMESTAMP, nullable=True))
    email_verified: bool = Field(default=False)

    def __repr__(self):
        return f"<User {self.email}>"