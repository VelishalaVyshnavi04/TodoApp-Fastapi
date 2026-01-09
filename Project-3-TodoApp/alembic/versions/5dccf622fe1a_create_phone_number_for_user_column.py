"""create phone number for user column

Revision ID: 5dccf622fe1a
Revises: 
Create Date: 2026-01-07 12:11:57.114512

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5dccf622fe1a'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('users', sa.Column('phonenumber', sa.String(), nullable=True))
    #here op refers to alembic operations module which helps us to perform various operations on the database schema
    #sa refers to sqlalchemy module which helps us to define the column type and other properties of the column

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'phonenumber')
