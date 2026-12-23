USE lab_booking;

-- 1. Tüm cihazları listeleme
SELECT * FROM equipment;


-- 2. Yeni cihaz ekleme (INSERT)
INSERT INTO equipment
(lab_id, equipment_name, serial_no, status)
VALUES
(1, 'Termometre', 'SN005', 'active');


-- 3. Eklenen cihazı gösterme (SELECT)
SELECT * FROM equipment
WHERE serial_no = 'SN005';


-- 4. Cihaz durumunu güncelleme (UPDATE)
UPDATE equipment
SET status = 'maintenance'
WHERE serial_no = 'SN005';


-- 5. Güncellenen cihazı gösterme
SELECT * FROM equipment
WHERE serial_no = 'SN005';


-- 6. Cihazı silme (DELETE)
DELETE FROM equipment
WHERE serial_no = 'SN005';


-- 7. Aktif cihazları listeleme (WHERE)
SELECT * FROM equipment
WHERE status = 'active';


-- 8. Cihazları isme göre sıralama (ORDER BY)
SELECT * FROM equipment
ORDER BY equipment_name ASC;


-- 9. Cihaz ve laboratuvar bilgileri (JOIN)
SELECT
    equipment.equipment_name,
    labs.lab_name
FROM equipment
JOIN labs ON equipment.lab_id = labs.lab_id;


-- 10. Toplam cihaz sayısı (COUNT)
SELECT COUNT(*) FROM equipment;


-- 11. Her laboratuvardaki cihaz sayısı (GROUP BY)
SELECT
    labs.lab_name,
    COUNT(equipment.equipment_id)
FROM labs
JOIN equipment ON labs.lab_id = equipment.lab_id
GROUP BY labs.lab_id, labs.lab_name;


-- 12. Kullanıcılar ve rolleri
SELECT
    users.full_name,
    roles.role_name
FROM users
JOIN roles ON users.role_id = roles.role_id;


-- 13. Sertifikası olan kullanıcılar ve cihazları
SELECT
    users.full_name,
    equipment.equipment_name,
    certifications.certified_at
FROM certifications
JOIN users ON certifications.user_id = users.user_id
JOIN equipment ON certifications.equipment_id = equipment.equipment_id;


-- 14. View ile rezervasyonları listeleme
SELECT * FROM v_booking_details;