-- DB-API examples. Use ? placeholders in SQLite; psycopg adapter translates to %s.
-- Add department
INSERT INTO departments(name, location, capacity) VALUES (?, ?, ?);
-- Add patient
INSERT INTO patients(name, medical_record_number, age, department_id) VALUES (?, ?, ?, ?);
-- Add doctor
INSERT INTO doctors(name, specialization) VALUES (?, ?);
-- Book patient with doctor
INSERT INTO appointments(patient_id, doctor_id, appointment_date) VALUES (?, ?, ?);
-- Patients in a department
SELECT id, name, medical_record_number, age, department_id, email
FROM patients WHERE department_id = ? ORDER BY name;
-- Count all appointments per doctor, including doctors with no appointments
SELECT d.id, d.name, d.specialization, COUNT(a.id) AS appointment_count
FROM doctors d LEFT JOIN appointments a ON a.doctor_id = d.id
GROUP BY d.id, d.name, d.specialization ORDER BY d.name;
-- Update (illustrative; set only requested columns)
UPDATE patients SET age = ? WHERE id = ?;
-- Delete patient / department
DELETE FROM patients WHERE id = ?;
DELETE FROM departments WHERE id = ?;
