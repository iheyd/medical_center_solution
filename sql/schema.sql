-- Base schema (mirrors Alembic 0001_initial; migration 0002 adds patients.email)
CREATE TABLE departments (
    id INTEGER PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
    location VARCHAR(200) NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity >= 0)
);
CREATE TABLE patients (
    id INTEGER PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    medical_record_number VARCHAR(40) NOT NULL UNIQUE,
    age INTEGER NOT NULL CHECK (age BETWEEN 0 AND 130),
    department_id INTEGER NULL REFERENCES departments(id) ON DELETE SET NULL
);
CREATE INDEX ix_patients_department_id ON patients(department_id);
CREATE TABLE doctors (
    id INTEGER PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    specialization VARCHAR(120) NOT NULL,
    UNIQUE(name, specialization)
);
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id INTEGER NOT NULL REFERENCES doctors(id) ON DELETE CASCADE,
    appointment_date TIMESTAMP NOT NULL CHECK (appointment_date >= '2000-01-01'),
    UNIQUE(doctor_id, appointment_date)
);
CREATE INDEX ix_appointments_patient_id ON appointments(patient_id);
CREATE INDEX ix_appointments_doctor_id ON appointments(doctor_id);
-- Migration 0002:
-- ALTER TABLE patients ADD COLUMN email VARCHAR(254) NULL;
