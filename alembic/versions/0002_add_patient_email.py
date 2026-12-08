"""Add optional patient email field."""
from alembic import op
import sqlalchemy as sa

revision = "0002_add_patient_email"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("patients", sa.Column("email", sa.String(254), nullable=True))

def downgrade():
    op.drop_column("patients", "email")
