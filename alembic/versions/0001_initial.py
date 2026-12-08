"""Create medical center tables."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("departments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("location", sa.String(200), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.CheckConstraint("capacity >= 0", name="ck_departments_capacity_nonnegative"),
        sa.UniqueConstraint("name", name="uq_departments_name"))
    op.create_table("patients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("medical_record_number", sa.String(40), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("department_id", sa.Integer(), nullable=True),
        sa.CheckConstraint("age >= 0 AND age <= 130", name="ck_patients_age_range"),
        sa.UniqueConstraint("medical_record_number", name="uq_patients_medical_record_number"),
        sa.ForeignKeyConstraint(["department_id"], ["departments.id"], ondelete="SET NULL"))
    op.create_index("ix_patients_department_id", "patients", ["department_id"])
    op.create_table("doctors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("specialization", sa.String(120), nullable=False),
        sa.UniqueConstraint("name", "specialization", name="uq_doctors_name_specialization"))
    op.create_table("appointments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("patient_id", sa.Integer(), nullable=False),
        sa.Column("doctor_id", sa.Integer(), nullable=False),
        sa.Column("appointment_date", sa.DateTime(), nullable=False),
        sa.CheckConstraint("appointment_date >= '2000-01-01'", name="ck_appointment_date_reasonable"),
        sa.UniqueConstraint("doctor_id", "appointment_date", name="uq_appointment_doctor_datetime"),
        sa.ForeignKeyConstraint(["patient_id"], ["patients.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["doctor_id"], ["doctors.id"], ondelete="CASCADE"))
    op.create_index("ix_appointments_patient_id", "appointments", ["patient_id"])
    op.create_index("ix_appointments_doctor_id", "appointments", ["doctor_id"])

def downgrade():
    op.drop_index("ix_appointments_doctor_id", table_name="appointments")
    op.drop_index("ix_appointments_patient_id", table_name="appointments")
    op.drop_table("appointments")
    op.drop_table("doctors")
    op.drop_index("ix_patients_department_id", table_name="patients")
    op.drop_table("patients")
    op.drop_table("departments")
