"""Business rules independent of the selected persistence implementation."""
from __future__ import annotations
from datetime import datetime
from app.repositories import Repository


class ValidationError(ValueError):
    pass


class MedicalCenterService:
    def __init__(self, repository: Repository):
        self.repo = repository

    @staticmethod
    def _text(value: str, field: str) -> str:
        value = value.strip()
        if not value:
            raise ValidationError(f"Поле «{field}» не должно быть пустым.")
        return value

    def add_department(self, name, location, capacity):
        if capacity < 0: raise ValidationError("Вместимость не может быть отрицательной.")
        return self.repo.add_department(self._text(name,"название"), self._text(location,"местоположение"), capacity)

    def add_patient(self, name, mrn, age, department_id):
        if not 0 <= age <= 130: raise ValidationError("Возраст должен быть от 0 до 130.")
        return self.repo.add_patient(self._text(name,"имя"), self._text(mrn,"номер медкарты"), age, department_id)

    def add_doctor(self, name, specialization):
        return self.repo.add_doctor(self._text(name,"имя врача"), self._text(specialization,"специализация"))

    def book_appointment(self, patient_id, doctor_id, appointment_date):
        if appointment_date < datetime(2000,1,1): raise ValidationError("Дата приёма должна быть не ранее 01.01.2000.")
        return self.repo.add_appointment(patient_id, doctor_id, appointment_date)

    def patients_by_department(self, department_id):
        return self.repo.patients_by_department(department_id)

    def update_patient(self, patient_id, name=None, age=None, department_id=None, set_department=False):
        if name is not None: name = self._text(name,"имя пациента")
        if age is not None and not 0 <= age <= 130: raise ValidationError("Возраст должен быть от 0 до 130.")
        if name is None and age is None and not set_department: raise ValidationError("Укажите хотя бы одно поле для изменения.")
        return self.repo.update_patient(patient_id,name,age,department_id,set_department)

    def delete_patient(self, patient_id): return self.repo.delete_patient(patient_id)
    def delete_department(self, department_id): return self.repo.delete_department(department_id)
    def appointment_counts(self): return self.repo.appointment_counts_by_doctor()
    def seed_demo(self): return self.repo.seed_demo()
