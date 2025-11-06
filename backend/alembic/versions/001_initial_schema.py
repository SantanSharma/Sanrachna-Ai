"""Initial schema for universal login system

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-11-06 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create tbl_users
    op.create_table(
        'tbl_users',
        sa.Column('userId', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('userName', sa.String(120), nullable=False),
        sa.Column('userEmail', sa.String(255), nullable=False),
        sa.Column('passwordHash', sa.String(255), nullable=False),
        sa.Column('isActive', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('createdAt', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('modifiedAt', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('userId'),
        sa.UniqueConstraint('userEmail')
    )
    op.create_index('ix_tbl_users_userEmail', 'tbl_users', ['userEmail'])

    # Create tbl_role
    op.create_table(
        'tbl_role',
        sa.Column('roleId', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('roleName', sa.String(64), nullable=False),
        sa.PrimaryKeyConstraint('roleId'),
        sa.UniqueConstraint('roleName')
    )

    # Create tbl_applications
    op.create_table(
        'tbl_applications',
        sa.Column('appId', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('appKey', sa.String(64), nullable=False),
        sa.Column('appName', sa.String(128), nullable=False),
        sa.PrimaryKeyConstraint('appId'),
        sa.UniqueConstraint('appKey')
    )

    # Create tbl_user_role (many-to-many)
    op.create_table(
        'tbl_user_role',
        sa.Column('userId', sa.Integer(), nullable=False),
        sa.Column('roleId', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['userId'], ['tbl_users.userId'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['roleId'], ['tbl_role.roleId'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('userId', 'roleId')
    )

    # Create tbl_user_app (many-to-many)
    op.create_table(
        'tbl_user_app',
        sa.Column('userId', sa.Integer(), nullable=False),
        sa.Column('appId', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['userId'], ['tbl_users.userId'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['appId'], ['tbl_applications.appId'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('userId', 'appId')
    )

    # Create tbl_refresh_tokens
    op.create_table(
        'tbl_refresh_tokens',
        sa.Column('tokenId', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('userId', sa.Integer(), nullable=False),
        sa.Column('tokenHash', sa.String(255), nullable=False),
        sa.Column('issuedAt', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('expiresAt', sa.DateTime(), nullable=False),
        sa.Column('revoked', sa.Boolean(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['userId'], ['tbl_users.userId'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('tokenId')
    )
    op.create_index('ix_tbl_refresh_tokens_userId', 'tbl_refresh_tokens', ['userId'])
    op.create_index('ix_tbl_refresh_tokens_expiresAt', 'tbl_refresh_tokens', ['expiresAt'])


def downgrade() -> None:
    op.drop_index('ix_tbl_refresh_tokens_expiresAt', 'tbl_refresh_tokens')
    op.drop_index('ix_tbl_refresh_tokens_userId', 'tbl_refresh_tokens')
    op.drop_table('tbl_refresh_tokens')
    op.drop_table('tbl_user_app')
    op.drop_table('tbl_user_role')
    op.drop_table('tbl_applications')
    op.drop_table('tbl_role')
    op.drop_index('ix_tbl_users_userEmail', 'tbl_users')
    op.drop_table('tbl_users')
