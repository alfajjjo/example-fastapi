"""Add the last necessary columns on posts table

Revision ID: c8a8240b97c9
Revises: 411196685811
Create Date: 2025-10-27 22:27:00.050937

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c8a8240b97c9'
down_revision: Union[str, Sequence[str], None] = '411196685811'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column('posts', sa.Column('published', sa.Boolean(), nullable=False, server_default='TRUE'))
    op.add_column('posts', sa.Column('created_at', sa.TIMESTAMP(timezone=False), nullable=False,
                                     server_default=sa.text('NOW()')))

    pass


def downgrade():
    op.drop_column('posts', 'published')
    op.drop_column('posts', 'created_at')
    pass
