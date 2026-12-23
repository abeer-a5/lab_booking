USE lab_booking;
-- 1. Roller ekleme
INSERT INTO roles (role_name)
VALUES
('admin'),
('student'),
('researcher');


-- 2. Kullanıcılar ekleme
INSERT INTO users (full_name, email, password_hash, role_id)
VALUES
('Ali Yilmaz', 'admin@example.com', 'pending', 1),
('Ayse Kaya', 'student@example.com', 'pending', 2),
('Mehmet Demir', 'researcher@example.com', 'pending', 3);


-- 3. Laboratuvarlar ekleme
INSERT INTO labs (lab_name)
VALUES
('Elektronik Laboratuvarı'),
('Fizik Laboratuvarı');


-- 4. Cihazlar ekleme
INSERT INTO equipment
(lab_id, equipment_name, serial_no, status)
VALUES
(1, 'Osiloskop', 'SN001', 'active'),
(1, 'Multimetre', 'SN002', 'active'),
(2, 'Mikroskop', 'SN003', 'active'),
(2, 'Hassas Terazi', 'SN004', 'active');


-- 5. Kullanıcıların eğitim sertifikaları
INSERT INTO certifications
(user_id, equipment_id, certified_at)
VALUES
(2, 1, CURRENT_DATE),
(2, 2, CURRENT_DATE),
(3, 1, CURRENT_DATE),
(3, 3, CURRENT_DATE);


-- 6. Cihaz bakım zamanı ekleme
INSERT INTO maintenance_windows
(equipment_id, window_no, start_time, end_time, reason)
VALUES
(4, 1,
'2027-01-10 09:00:00',
'2027-01-10 12:00:00',
'Periyodik bakım');


-- 7. Rezervasyonlar ekleme
INSERT INTO bookings
(user_id, equipment_id, start_time, end_time)
VALUES
(2, 1,
'2027-01-10 10:00:00',
'2027-01-10 11:00:00'),

(3, 3,
'2027-01-10 13:00:00',
'2027-01-10 14:00:00');


-- Eklenen verileri kontrol etme
SELECT * FROM roles;
SELECT * FROM users;
SELECT * FROM labs;
SELECT * FROM equipment;
SELECT * FROM certifications;
SELECT * FROM maintenance_windows;
SELECT * FROM bookings;