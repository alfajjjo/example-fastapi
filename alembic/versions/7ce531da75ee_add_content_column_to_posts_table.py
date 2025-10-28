"""Add content column to posts table

Revision ID: 7ce531da75ee
Revises: ab3c13442eb5
Create Date: 2025-10-27 21:55:35.601949

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7ce531da75ee'
down_revision: Union[str, Sequence[str], None] = 'ab3c13442eb5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column('posts', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade():
    op.drop_column('posts', 'content')
    pass
