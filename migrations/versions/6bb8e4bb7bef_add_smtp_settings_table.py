"""add smtp settings table

Revision ID: 6bb8e4bb7bef
Revises: 4ef8bce06ac5
Create Date: 2026-02-09 16:58:00.150529
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid

# revision identifiers, used by Alembic.
revision: str = "6bb8e4bb7bef"
down_revision: Union[str, Sequence[str], None] = "4ef8bce06ac5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "smtp_settings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("created_at", postgresql.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", postgresql.TIMESTAMP(), nullable=True),
        sa.Column("organizationId", sa.String(), nullable=True),
        sa.Column("smtp_server", sa.String(), nullable=False),
        sa.Column("smtp_port", sa.Integer(), nullable=False),
        sa.Column("smtp_username", sa.String(), nullable=False),
        sa.Column("smtp_password", sa.String(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
    )

    op.create_index(
        "ix_smtp_settings_organizationId",
        "smtp_settings",
        ["organizationId"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_smtp_settings_organizationId", table_name="smtp_settings")
    op.drop_table("smtp_settings")