"""Interactive console UI. Run with: python -m app.main"""
from __future__ import annotations
from datetime import datetime
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.db import engine
from app.logic import MedicalCenterService
from app.models import Base
from app.repositories import ORMRepository, SQLRepository


def integer(prompt: str) -> int:
    return int(input(prompt).strip())


def show_rows(rows):
    if not rows:
        print("Записей не найдено.")
        return
    for row in rows:
        print(" | ".join(f"{key}: {value}" for key, value in row.items()))


def run_menu(service: MedicalCenterService):
    while True:
        print("\n--- Медицинский центр ---")
        print("1. Добавить отделение")
        print("2. Добавить пациента")
        print("3. Добавить врача")
        print("4. Записать пациента на приём")
        print("5. Пациенты отделения")
        print("6. Обновить пациента")
        print("7. Удалить пациента")
        print("8. Удалить отделение")
        print("9. Количество приёмов по врачам")
        print("d. Добавить демонстрационные данные")
        print("0. Выход")
        choice = input("Выберите действие: ").strip().lower()
        try:
            if choice == "0": return
            elif choice == "1":
                new_id = service.add_department(input("Название: "),input("Местоположение: "),integer("Вместимость: ")); print(f"Отделение создано, id={new_id}")
            elif choice == "2":
                dep_text = input("ID отделения (пусто — без отделения): ").strip()
                new_id = service.add_patient(input("Имя: "),input("Номер медкарты: "),integer("Возраст: "),int(dep_text) if dep_text else None); print(f"Пациент создан, id={new_id}")
            elif choice == "3":
                new_id = service.add_doctor(input("Имя врача: "),input("Специализация: ")); print(f"Врач создан, id={new_id}")
            elif choice == "4":
                patient_id=integer("ID пациента: "); doctor_id=integer("ID врача: "); date=datetime.fromisoformat(input("Дата и время (ГГГГ-ММ-ДД ЧЧ:ММ): ").strip()); new_id=service.book_appointment(patient_id,doctor_id,date); print(f"Приём создан, id={new_id}")
            elif choice == "5": show_rows(service.patients_by_department(integer("ID отделения: ")))
            elif choice == "6":
                pid=integer("ID пациента: "); name=input("Новое имя (Enter — без изменения): ").strip() or None
                age_text=input("Новый возраст (Enter — без изменения): ").strip(); age=int(age_text) if age_text else None
                dep_text=input("Новый ID отделения (число), '-' — снять отделение, Enter — без изменения: ").strip()
                set_dep=bool(dep_text); dep_id=None if dep_text == "-" else (int(dep_text) if dep_text else None)
                print("Пациент обновлён." if service.update_patient(pid,name,age,dep_id,set_dep) else "Пациент не найден.")
            elif choice == "7": print("Удалён." if service.delete_patient(integer("ID пациента: ")) else "Пациент не найден.")
            elif choice == "8": print("Удалено. Пациенты сохранены без отделения." if service.delete_department(integer("ID отделения: ")) else "Отделение не найдено.")
            elif choice == "9": show_rows(service.appointment_counts())
            elif choice == "d": service.seed_demo()
            else: print("Неизвестная команда.")
        except (ValueError, TypeError) as exc:
            print(f"Ошибка ввода: {exc}")
        except IntegrityError as exc:
            print(f"Нарушено ограничение базы данных (проверьте ID, уникальность и конфликт времени): {exc.orig}")
        except Exception as exc:
            print(f"Ошибка операции; транзакция отменена: {exc}")


def main():
    print("Режим доступа к БД:\n1 — SQL (DB-API 2.0)\n2 — ORM (SQLAlchemy)")
    mode=input("Выберите режим [1/2]: ").strip()
    if mode not in ("1","2"):
        print("Нужно выбрать 1 или 2."); return
    # Normally Alembic handles schema. create_all is a convenience for fresh local runs.
    Base.metadata.create_all(engine)
    repository=SQLRepository() if mode == "1" else ORMRepository()
    run_menu(MedicalCenterService(repository))

if __name__ == "__main__":
    main()
