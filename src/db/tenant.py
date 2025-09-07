from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.types import String
from typing import Optional, List
from enum import Enum
from datetime import datetime
from utils.globals import UserRole
import uuid

class Tenant(SQLModel, table=True):
    __tablename__ = "Tenant"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    orgnizationid: uuid.UUID = Field(default="")
    client_id: str = Column(String, unique=True, index=True)
    client_secret: str = Column(String)
    tenant_id: str = Column(String)
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now()))
    status: int = Field(default=1)

    def __repr__(self):
        return f"<Org {self.name}>"