"""SQLAlchemy 2.x ORM models for the medical center."""
from __future__ import annotations

from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (CheckConstraint("capacity >= 0", name="ck_departments_capacity_nonnegative"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)

    patients: Mapped[list[Patient]] = relationship(back_populates="department")


class Patient(Base):
    __tablename__ = "patients"
    __table_args__ = (
        UniqueConstraint("medical_record_number", name="uq_patients_medical_record_number"),
        CheckConstraint("age >= 0 AND age <= 130", name="ck_patients_age_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    medical_record_number: Mapped[str] = mapped_column(String(40), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
    )
    email: Mapped[str | None] = mapped_column(String(254), nullable=True)

    department: Mapped[Department | None] = relationship(back_populates="patients")
    appointments: Mapped[list[Appointment]] = relationship(
        back_populates="patient", cascade="all, delete-orphan", passive_deletes=True
    )


class Doctor(Base):
    __tablename__ = "doctors"
    __table_args__ = (UniqueConstraint("name", "specialization", name="uq_doctors_name_specialization"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    specialization: Mapped[str] = mapped_column(String(120), nullable=False)

    appointments: Mapped[list[Appointment]] = relationship(
        back_populates="doctor", cascade="all, delete-orphan", passive_deletes=True
    )


class Appointment(Base):
    __tablename__ = "appointments"
    __table_args__ = (
        UniqueConstraint("doctor_id", "appointment_date", name="uq_appointment_doctor_datetime"),
        CheckConstraint("appointment_date >= '2000-01-01'", name="ck_appointment_date_reasonable"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    doctor_id: Mapped[int] = mapped_column(
        ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    appointment_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    patient: Mapped[Patient] = relationship(back_populates="appointments")
    doctor: Mapped[Doctor] = relationship(back_populates="appointments")
