"""Small smoke test for both persistence adapters. Run: python -m tests"""
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base
from app.logic import MedicalCenterService
from app.repositories import ORMRepository, SQLRepository


def exercise(repo):
    svc = MedicalCenterService(repo)
    dep = svc.add_department("Проверочное отделение", "Тестовая площадка", 5)
    patient = svc.add_patient("Тестовый пациент", "TEST-001", 31, dep)
    doctor = svc.add_doctor("Тестовый врач", "Терапевт")
    svc.book_appointment(patient, doctor, datetime(2026, 5, 1, 10, 0))
    assert svc.patients_by_department(dep)[0]["medical_record_number"] == "TEST-001"
    assert svc.appointment_counts()[0]["appointment_count"] == 1
    assert svc.update_patient(patient, age=32)
    assert svc.delete_patient(patient)
    assert svc.delete_department(dep)


def main():
    # SQL DB-API: isolated temporary on-disk SQLite database.
    import tempfile, os
    handle, path = tempfile.mkstemp(suffix=".db"); os.close(handle)
    try:
        engine = create_engine("sqlite:///" + path)
        Base.metadata.create_all(engine)
        exercise(SQLRepository("sqlite:///" + path))
        engine.dispose()
    finally:
        os.unlink(path)
    # ORM: isolated in-memory SQLite database.
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    exercise(ORMRepository(engine))
    print("Оба адаптера прошли smoke-тест.")

if __name__ == "__main__": main()
