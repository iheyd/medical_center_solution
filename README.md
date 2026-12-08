# Медицинский центр — решение задания (вариант 6)

Приложение управляет отделениями, пациентами, врачами и записями на приём. Одна бизнес-логика работает с двумя реализациями хранилища: DB-API 2.0 (SQL) и SQLAlchemy ORM. При запуске можно выбрать режим в консольном меню. По умолчанию используется SQLite, поэтому пример запускается без установки PostgreSQL. Для PostgreSQL задайте `DATABASE_URL`.

## Структура

- `app/models.py` — ORM-модели и связи.
- `app/repositories.py` — единый интерфейс операций, SQL и ORM реализации.
- `app/logic.py` — общая бизнес-логика/валидация.
- `app/db.py` — подключение к базе.
- `app/main.py` — консольное меню.
- `alembic/` — миграции.
- `sql/` — схема и DB-API реализация.

## Установка и запуск

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.main
```

Выберите `1 — SQL` либо `2 — ORM`. Оба режима используют ту же базу и содержат одинаковый набор функций.

Для PostgreSQL:

```bash
# Linux/macOS
export DATABASE_URL='postgresql+psycopg://user:password@localhost:5432/medical_center'
# Windows PowerShell
$env:DATABASE_URL='postgresql+psycopg://user:password@localhost:5432/medical_center'
alembic upgrade head
python -m app.main
```

Без `DATABASE_URL` применяется файл `medical_center.db` в корне проекта.

## Демонстрационные данные

В меню выберите `d`. Идемпотентное заполнение добавит минимум 3 отделения, 8 пациентов, 4 врача и 10 приёмов (если база ещё пуста). Все записи вымышлены.

## Функции

- Добавление Department, Patient, Doctor и Appointment.
- Список пациентов конкретного отделения.
- Назначение пациента к врачу с датой и временем приёма.
- Обновление имени, возраста и/или отделения пациента.
- Удаление пациента или отделения (удаляются связанные записи на приём; при удалении отделения пациенты переводятся в `NULL`, не удаляются).
- Подсчёт числа приёмов каждого врача, включая врачей без приёмов.

## Миграции

```bash
alembic revision --autogenerate -m "описание изменения"
alembic upgrade head
alembic downgrade -1
```

Миграция `0001_initial` создаёт все таблицы. `0002_add_patient_email` — пример изменения схемы; email допускает `NULL`, поэтому старые записи сохраняются. Для новой пустой БД достаточно `alembic upgrade head`.

## Отношения ER

```text
Department 1 ─── 0..N Patient
Patient    1 ─── 0..N Appointment N..0 ─── 1 Doctor
```

В исходном задании `department_id` указан у пациента и назван связью один-ко-многим; поле сделано nullable, чтобы разрешить удаление отделения без удаления пациента. `Appointment` связывает Patient и Doctor и хранит дату/время.

## Примечания по DB-API

SQL режим использует `sqlite3` DB-API 2.0 для SQLite и `psycopg` для PostgreSQL. Все запросы параметризованы, идентификаторы таблиц/столбцов не подставляются из пользовательского ввода. ORM режим использует SQLAlchemy 2.x. Транзакции фиксируются на успешной операции и откатываются при исключениях.
