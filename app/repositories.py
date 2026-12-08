"""Persistence adapters: DB-API SQL and SQLAlchemy ORM.

Both adapters implement the same small repository API. SQL values are always
bound parameters; no user-controlled SQL fragments are constructed.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.db import engine
from app.models import Appointment, Department, Doctor, Patient


class Repository(Protocol):
    def add_department(self, name: str, location: str, capacity: int) -> int: ...
    def add_patient(self, name: str, medical_record_number: str, age: int, department_id: int | None) -> int: ...
    def add_doctor(self, name: str, specialization: str) -> int: ...
    def add_appointment(self, patient_id: int, doctor_id: int, appointment_date: datetime) -> int: ...
    def patients_by_department(self, department_id: int) -> list[dict[str, Any]]: ...
    def update_patient(self, patient_id: int, name: str | None, age: int | None, department_id: int | None, set_department: bool) -> bool: ...
    def delete_patient(self, patient_id: int) -> bool: ...
    def delete_department(self, department_id: int) -> bool: ...
    def appointment_counts_by_doctor(self) -> list[dict[str, Any]]: ...
    def seed_demo(self) -> None: ...


class SQLRepository:
    """Portable DB-API implementation (sqlite3 or psycopg 3)."""
    def __init__(self, url: str | None = None):
        from app.db import database_url
        self.url = url or database_url()
        self.sqlite = self.url.startswith("sqlite")
        if self.sqlite:
            import sqlite3
            path = self.url.removeprefix("sqlite:///")
            self._connect = lambda: sqlite3.connect(path, timeout=15)
        else:
            import psycopg
            from sqlalchemy.engine import make_url
            parsed = make_url(self.url)
            self._connect = lambda: psycopg.connect(
                host=parsed.host, port=parsed.port, dbname=parsed.database,
                user=parsed.username, password=parsed.password,
            )

    def _run(self, sql: str, params: tuple = (), fetch: bool = False, many: bool = False):
        conn = self._connect()
        try:
            if self.sqlite:
                conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            query = sql if self.sqlite else sql.replace("?", "%s")
            if many:
                cur.executemany(query, params)
            else:
                cur.execute(query, params)
            result = cur.fetchall() if fetch else None
            last_id = getattr(cur, "lastrowid", None)
            if not self.sqlite and not fetch and "RETURNING id" in query.upper():
                row = cur.fetchone()
                last_id = row[0] if row else None
            conn.commit()
            return result if fetch else last_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def add_department(self, name, location, capacity):
        sql = "INSERT INTO departments(name, location, capacity) VALUES (?, ?, ?)"
        if not self.sqlite:
            sql += " RETURNING id"
        return self._run(sql, (name, location, capacity))

    def add_patient(self, name, medical_record_number, age, department_id):
        sql = "INSERT INTO patients(name, medical_record_number, age, department_id) VALUES (?, ?, ?, ?)"
        if not self.sqlite:
            sql += " RETURNING id"
        return self._run(sql, (name, medical_record_number, age, department_id))

    def add_doctor(self, name, specialization):
        sql = "INSERT INTO doctors(name, specialization) VALUES (?, ?)"
        if not self.sqlite:
            sql += " RETURNING id"
        return self._run(sql, (name, specialization))

    def add_appointment(self, patient_id, doctor_id, appointment_date):
        sql = "INSERT INTO appointments(patient_id, doctor_id, appointment_date) VALUES (?, ?, ?)"
        value = appointment_date.isoformat(sep=" ")
        if not self.sqlite:
            sql += " RETURNING id"
            value = appointment_date
        return self._run(sql, (patient_id, doctor_id, value))

    def patients_by_department(self, department_id):
        rows = self._run(
            "SELECT id, name, medical_record_number, age, department_id, email FROM patients WHERE department_id = ? ORDER BY name",
            (department_id,), fetch=True,
        )
        return [dict(zip(("id", "name", "medical_record_number", "age", "department_id", "email"), row)) for row in rows]

    def update_patient(self, patient_id, name, age, department_id, set_department):
        fields, params = [], []
        if name is not None:
            fields.append("name = ?"); params.append(name)
        if age is not None:
            fields.append("age = ?"); params.append(age)
        if set_department:
            fields.append("department_id = ?"); params.append(department_id)
        if not fields:
            return False
        params.append(patient_id)
        sql = f"UPDATE patients SET {', '.join(fields)} WHERE id = ?"
        conn = self._connect()
        try:
            if self.sqlite:
                conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor(); cur.execute(sql if self.sqlite else sql.replace("?", "%s"), tuple(params))
            changed = cur.rowcount > 0; conn.commit(); return changed
        except Exception:
            conn.rollback(); raise
        finally:
            conn.close()

    def delete_patient(self, patient_id):
        return self._delete("DELETE FROM patients WHERE id = ?", (patient_id,))

    def delete_department(self, department_id):
        return self._delete("DELETE FROM departments WHERE id = ?", (department_id,))

    def _delete(self, sql, params):
        conn = self._connect()
        try:
            if self.sqlite:
                conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor(); cur.execute(sql if self.sqlite else sql.replace("?", "%s"), params)
            changed = cur.rowcount > 0; conn.commit(); return changed
        except Exception:
            conn.rollback(); raise
        finally:
            conn.close()

    def appointment_counts_by_doctor(self):
        rows = self._run(
            "SELECT d.id, d.name, d.specialization, COUNT(a.id) AS appointment_count "
            "FROM doctors d LEFT JOIN appointments a ON a.doctor_id = d.id "
            "GROUP BY d.id, d.name, d.specialization ORDER BY d.name",
            fetch=True,
        )
        return [dict(zip(("id", "name", "specialization", "appointment_count"), row)) for row in rows]

    def seed_demo(self):
        if self._run("SELECT id FROM departments LIMIT 1", fetch=True):
            print("Данные уже существуют — demo-заполнение пропущено.")
            return
        for row in [("Терапия", "Корпус A, 1 этаж", 20), ("Кардиология", "Корпус A, 2 этаж", 12), ("Неврология", "Корпус B, 1 этаж", 10)]:
            self.add_department(*row)
        for row in [("Анна Смирнова", "MRN-1001", 34, 1), ("Иван Петров", "MRN-1002", 52, 1), ("Мария Соколова", "MRN-1003", 27, 2), ("Олег Волков", "MRN-1004", 61, 2), ("Елена Кузнецова", "MRN-1005", 43, 3), ("Павел Орлов", "MRN-1006", 19, 3), ("Нина Фёдорова", "MRN-1007", 75, 1), ("Денис Морозов", "MRN-1008", 38, 2)]:
            self.add_patient(*row)
        for row in [("Алексей Иванов", "Терапевт"), ("Ольга Белова", "Кардиолог"), ("Сергей Ким", "Невролог"), ("Ирина Павлова", "Терапевт")]:
            self.add_doctor(*row)
        bookings = [(1,1,1),(2,1,2),(3,2,1),(4,2,2),(5,3,1),(6,3,2),(7,4,1),(8,1,3),(1,2,4),(3,3,5)]
        for patient_id, doctor_id, offset in bookings:
            self.add_appointment(patient_id, doctor_id, datetime(2026, 1, 10 + offset, 9 + offset % 6, 0))


class ORMRepository:
    def __init__(self, bind=engine):
        self.sessions = sessionmaker(bind=bind, expire_on_commit=False)

    def _write(self, operation):
        with self.sessions.begin() as session:
            return operation(session)

    def add_department(self, name, location, capacity):
        return self._write(lambda s: self._add(s, Department(name=name, location=location, capacity=capacity)))

    def add_patient(self, name, medical_record_number, age, department_id):
        return self._write(lambda s: self._add(s, Patient(name=name, medical_record_number=medical_record_number, age=age, department_id=department_id)))

    def add_doctor(self, name, specialization):
        return self._write(lambda s: self._add(s, Doctor(name=name, specialization=specialization)))

    def add_appointment(self, patient_id, doctor_id, appointment_date):
        return self._write(lambda s: self._add(s, Appointment(patient_id=patient_id, doctor_id=doctor_id, appointment_date=appointment_date)))

    @staticmethod
    def _add(session: Session, obj):
        session.add(obj); session.flush(); return obj.id

    def patients_by_department(self, department_id):
        with self.sessions() as s:
            rows = s.scalars(select(Patient).where(Patient.department_id == department_id).order_by(Patient.name)).all()
            return [dict(id=p.id, name=p.name, medical_record_number=p.medical_record_number, age=p.age, department_id=p.department_id, email=p.email) for p in rows]

    def update_patient(self, patient_id, name, age, department_id, set_department):
        def op(s):
            patient = s.get(Patient, patient_id)
            if patient is None: return False
            if name is not None: patient.name = name
            if age is not None: patient.age = age
            if set_department: patient.department_id = department_id
            return True
        return self._write(op)

    def delete_patient(self, patient_id):
        return self._write(lambda s: s.execute(delete(Patient).where(Patient.id == patient_id)).rowcount > 0)

    def delete_department(self, department_id):
        return self._write(lambda s: s.execute(delete(Department).where(Department.id == department_id)).rowcount > 0)

    def appointment_counts_by_doctor(self):
        stmt = select(Doctor.id, Doctor.name, Doctor.specialization, func.count(Appointment.id).label("appointment_count")).outerjoin(Appointment).group_by(Doctor.id).order_by(Doctor.name)
        with self.sessions() as s:
            return [dict(row._mapping) for row in s.execute(stmt)]

    def seed_demo(self):
        with self.sessions() as s:
            if s.scalar(select(Department.id).limit(1)) is not None:
                print("Данные уже существуют — demo-заполнение пропущено.")
                return
        ids = []
        for name, location, capacity in [("Терапия", "Корпус A, 1 этаж", 20), ("Кардиология", "Корпус A, 2 этаж", 12), ("Неврология", "Корпус B, 1 этаж", 10)]:
            ids.append(self.add_department(name, location, capacity))
        patients = []
        data = [("Анна Смирнова", "MRN-1001", 34, ids[0]), ("Иван Петров", "MRN-1002", 52, ids[0]), ("Мария Соколова", "MRN-1003", 27, ids[1]), ("Олег Волков", "MRN-1004", 61, ids[1]), ("Елена Кузнецова", "MRN-1005", 43, ids[2]), ("Павел Орлов", "MRN-1006", 19, ids[2]), ("Нина Фёдорова", "MRN-1007", 75, ids[0]), ("Денис Морозов", "MRN-1008", 38, ids[1])]
        for row in data: patients.append(self.add_patient(*row))
        doctors = [self.add_doctor(*row) for row in [("Алексей Иванов", "Терапевт"), ("Ольга Белова", "Кардиолог"), ("Сергей Ким", "Невролог"), ("Ирина Павлова", "Терапевт")]]
        for p, d, offset in [(patients[0],doctors[0],1),(patients[1],doctors[0],2),(patients[2],doctors[1],1),(patients[3],doctors[1],2),(patients[4],doctors[2],1),(patients[5],doctors[2],2),(patients[6],doctors[3],1),(patients[7],doctors[0],3),(patients[0],doctors[1],4),(patients[2],doctors[2],5)]:
            self.add_appointment(p, d, datetime(2026, 1, 10 + offset, 9 + offset % 6, 0))
