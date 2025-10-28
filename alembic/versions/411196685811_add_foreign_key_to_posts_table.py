"""Add foreign key to posts table

Revision ID: 411196685811
Revises: 61559a4c3a7b
Create Date: 2025-10-27 22:14:27.527080

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '411196685811'
down_revision: Union[str, Sequence[str], None] = '61559a4c3a7b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.add_column('posts',sa.Column('owner_id', sa.Integer(), nullable=False))
    op.create_foreign_key(
        'posts_users_fk','posts',
        'users',['owner_id'], remote_cols=['id'], ondelete='CASCADE' )
    pass


def downgrade():
    op.drop_constraint('posts_users_fk', 'posts', type_='foreignkey')
    op.drop_column('posts', 'owner_id')
    pass
