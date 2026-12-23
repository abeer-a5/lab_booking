USE lab_booking;

-- 1. Trigger(Tetiklemek)
-- Rezervasyon eklenmeden önce kontroller yapılır

DELIMITER // 

CREATE TRIGGER trg_check_booking
BEFORE INSERT ON bookings
FOR EACH ROW -- Eklenen her satırda uygulanır.
BEGIN -- البداية 

    -- Cihaz aktif mi?
    IF NOT EXISTS ( -- Eğer hiçbir kayıt gerekliliği karşılamıyorsa
        SELECT 1 FROM equipment
        WHERE equipment_id = NEW.equipment_id -- Ayırmak istediğimiz cihazı arıyoruz.
        AND status = 'active'
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cihaz aktif değil';
    END IF;

    -- Kullanıcının sertifikası var mı?
    IF NOT EXISTS (
        SELECT 1 FROM certifications
        -- Yeni rezervasyondaki kullanıcı numarasıyla aynı olan bir sertifika arayın.
        WHERE user_id = NEW.user_id
        AND equipment_id = NEW.equipment_id 
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Sertifika gerekli';
    END IF;

    -- Aynı saatlerde başka rezervasyon var mı?
    IF EXISTS (
        SELECT 1 FROM bookings
        WHERE equipment_id = NEW.equipment_id -- Aynı cihaz mı?
        AND status = 'confirmed'
        AND start_time < NEW.end_time 
        AND end_time > NEW.start_time -- onceki bitti mi ?
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cihaz bu saatlerde dolu';
    END IF;

    -- Cihaz bakımda mı?
    IF EXISTS (
        SELECT 1 FROM maintenance_windows
        WHERE equipment_id = NEW.equipment_id
        AND start_time < NEW.end_time
        AND end_time > NEW.start_time
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cihaz bakımda';
    END IF;

END //


-- 2. Stored Procedure
-- Rezervasyonu iptal etmek için

CREATE PROCEDURE sp_cancel_booking( -- İşlem adı
    IN p_booking_id INT -- Kullanıcıdan bir bilgi alıyoruz
)                       --  iptal etmek istediğimiz rezervasyon numarası.  
BEGIN

    -- Rezervasyonu silmeden durumunu değiştir
    UPDATE bookings -- Rezervasyon programını değiştir
    SET status = 'cancelled'
    WHERE booking_id = p_booking_id -- Gerekli rezervasyonu belirtin.
    AND status = 'confirmed';

END //

DELIMITER ;


-- 3. View
-- Rezervasyon bilgilerini bir arada gösterme

CREATE VIEW v_booking_details AS
SELECT
    bookings.booking_id,         -- Rezervasyon numarası (Tablo_adı.Sütun_adı)
    users.full_name,
    equipment.equipment_name,        -- Cihaz Adı
    labs.lab_name,                   -- Laboratuvar adı
    bookings.start_time,
    bookings.end_time,
    bookings.status

FROM bookings

-- Kullanıcı tablosu ile bağlantı
JOIN users ON bookings.user_id = users.user_id

-- Cihaz tablosu ile bağlantı
JOIN equipment ON bookings.equipment_id = equipment.equipment_id

-- Laboratuvar tablosu ile bağlantı
JOIN labs ON equipment.lab_id = labs.lab_id; 

SELECT * FROM v_booking_details;