"""add recipe category"""

from alembic import op
import sqlalchemy as sa

revision = '8a221156f350'
down_revision = '32eef3ad35f6'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("recipes", schema=None) as batch_op:
        batch_op.add_column(sa.Column("category", sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table("recipes", schema=None) as batch_op:
        batch_op.drop_column("category")
