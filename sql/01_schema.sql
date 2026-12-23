CREATE DATABASE lab_booking;
USE lab_booking;

-- 1. Roller
CREATE TABLE roles (
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(20) NOT NULL UNIQUE
);

-- 2. Kullanıcılar
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(80) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,

    -- İlk tablo ile bağlantı
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

-- 3. Laboratuvarlar
CREATE TABLE labs (
    lab_id INT PRIMARY KEY AUTO_INCREMENT,
    lab_name VARCHAR(80) NOT NULL UNIQUE
);

-- 4. Cihazlar
CREATE TABLE equipment (
    equipment_id INT PRIMARY KEY AUTO_INCREMENT,
    lab_id INT NOT NULL,
    equipment_name VARCHAR(100) NOT NULL,
    serial_no VARCHAR(40) NOT NULL UNIQUE,
    status ENUM('active', 'maintenance', 'retired')
        NOT NULL DEFAULT 'active',

    -- Lab tablosu ile bağlantı
    FOREIGN KEY (lab_id) REFERENCES labs(lab_id)
);

-- 5. Rezervasyonlar
CREATE TABLE bookings (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL, -- Kullanıcı tablosundan
    equipment_id INT NOT NULL, -- İstediği cihazın numarası
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,

    -- Rezervasyon onaylandı, iptal edildi, tamamlandı
    status ENUM('confirmed', 'cancelled', 'completed')
        NOT NULL DEFAULT 'confirmed',

    -- Kullanıcı tablosu ile bağlantı
    FOREIGN KEY (user_id) REFERENCES users(user_id),

    -- Cihazlar tablosu ile bağlantı
    FOREIGN KEY (equipment_id)
        REFERENCES equipment(equipment_id),

    CHECK (end_time > start_time),

    -- Arama işlemlerini hızlandırmak için kullanılır
    INDEX idx_booking_time
        (equipment_id, start_time, end_time)
);

-- 6. Eğitim sertifikaları
CREATE TABLE certifications (
    user_id INT NOT NULL, -- Her sertifika kullanıcı ile bağlı
    equipment_id INT NOT NULL, -- Hangi cihaz için sertifika aldı
    certified_at DATE NOT NULL, -- Tarih

    PRIMARY KEY (user_id, equipment_id), -- Tekrarı engelleme

    FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE, -- Kullanıcı silinirse sertifikası da silinir

    FOREIGN KEY (equipment_id)
        REFERENCES equipment(equipment_id)
        ON DELETE CASCADE
);

-- 7. Bakım zamanları
CREATE TABLE maintenance_windows (
    equipment_id INT NOT NULL,
    window_no INT NOT NULL,
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,
    reason VARCHAR(200),

    PRIMARY KEY (equipment_id, window_no),

    FOREIGN KEY (equipment_id)
        REFERENCES equipment(equipment_id)
        ON DELETE CASCADE,

    CHECK (end_time > start_time)
);
SHOW TABLES;
SHOW TABLES FROM lab_booking;