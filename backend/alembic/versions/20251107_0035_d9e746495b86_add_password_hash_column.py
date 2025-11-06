"""add_password_hash_column

Revision ID: d9e746495b86
Revises: 001_initial_schema
Create Date: 2025-11-07 00:35:27.643740

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd9e746495b86'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add passwordHash column to tbl_users
    op.add_column('tbl_users', 
        sa.Column('passwordHash', sa.String(255), nullable=False, server_default='')
    )


def downgrade() -> None:
    # Remove passwordHash column from tbl_users
    op.drop_column('tbl_users', 'passwordHash')
