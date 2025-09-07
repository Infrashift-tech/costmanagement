from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.types import String
from typing import Optional, List
from enum import Enum
from datetime import datetime
from utils.globals import UserRole
import uuid

class Subscription(SQLModel, table=True):
    __tablename__ = "Subscription"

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
    subscription_id: str = Column(String, unique=True, index=True)
    display_name: str = Column(String)
    state: str = Column(String)
    user_email: str = Field(default="")
    orgnizationid: uuid.UUID  = Field(default="")
    status: int = Field(default=1)

    def __repr__(self):
        return f"<Org {self.name}>"