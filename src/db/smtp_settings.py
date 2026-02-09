from sqlmodel import SQLModel, Field, Column
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.types import String
from typing import Optional
from datetime import datetime
import uuid


class SmtpSettings(SQLModel, table=True):
    __tablename__ = "smtp_settings"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )

    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.utcnow()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.utcnow()))

    organizationId: Optional[str] = Field(default=None, index=True)

    smtp_server: str = Field(sa_column=Column(String, nullable=False))
    smtp_port: int = Field(default=587)
    smtp_username: str = Field(sa_column=Column(String, nullable=False))
    smtp_password: str = Field(sa_column=Column(String, nullable=False))

    is_active: bool = Field(default=True)