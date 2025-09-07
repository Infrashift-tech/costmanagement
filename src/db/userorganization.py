from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.types import String
from typing import Optional, List
from enum import Enum
from datetime import datetime
from utils.globals import UserRole
import uuid

class UserOrganization(SQLModel, table=True):
    __tablename__ = "UserOrganization"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    user_id: uuid.UUID = Field(default="")
    organization_id: uuid.UUID = Field(default="")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now()))

    def __repr__(self):
        return f"<Org {self.name}>"