"""add oauth fields

Revision ID: add_oauth_fields
Revises: d9e746495b86
Create Date: 2024-11-07 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_oauth_fields'
down_revision: Union[str, None] = 'd9e746495b86'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add OAuth provider and ID columns
    op.add_column('tbl_users', sa.Column('oauthProvider', sa.String(50), nullable=True))
    op.add_column('tbl_users', sa.Column('oauthId', sa.String(255), nullable=True))
    
    # Make passwordHash nullable for OAuth users
    op.alter_column('tbl_users', 'passwordHash',
                    existing_type=sa.String(255),
                    nullable=True)
    
    # Add index for faster OAuth lookups
    op.create_index('idx_oauth_provider_id', 'tbl_users', ['oauthProvider', 'oauthId'])


def downgrade() -> None:
    op.drop_index('idx_oauth_provider_id', table_name='tbl_users')
    op.alter_column('tbl_users', 'passwordHash',
                    existing_type=sa.String(255),
                    nullable=False)
    op.drop_column('tbl_users', 'oauthId')
    op.drop_column('tbl_users', 'oauthProvider')
