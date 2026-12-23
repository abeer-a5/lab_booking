# Lab Booking

## Proje Hakkında

Lab Booking, üniversite laboratuvarlarındaki cihazların
rezervasyon işlemlerini yönetmek için geliştirilmiş
bir web uygulamasıdır.

Projenin amacı rezervasyon çakışmalarını önlemek,
cihaz kullanımını düzenlemek ve bakım süreçlerini
kolaylaştırmaktır.

## Kullanılan Teknolojiler

- Python
- Flask
- MySQL
- PyMySQL
- HTML, CSS ve JavaScript
- Visual Studio Code
- MySQL Workbench
- Git ve GitHub

## Sistem Özellikleri

- Kullanıcı kaydı ve giriş işlemleri
- Yönetici paneli
- Cihaz listeleme, ekleme, güncelleme ve silme
- Rezervasyon oluşturma, düzenleme ve iptal etme
- Rezervasyon çakışmalarının kontrolü
- Sertifika yönetimi
- Cihaz bakım zamanlarının yönetimi

## Veritabanı Tabloları

| Tablo | Açıklama |
|---|---|
| roles | Kullanıcı rolleri |
| users | Kullanıcı bilgileri |
| labs | Laboratuvar bilgileri |
| equipment | Laboratuvar cihazları |
| bookings | Rezervasyon bilgileri |
| certifications | Kullanıcı sertifikaları |
| maintenance_windows | Cihaz bakım zamanları |

## Veritabanı Özellikleri

- Primary Key ve Foreign Key
- Composite Primary Key
- UNIQUE ve CHECK kısıtlamaları
- Index
- Trigger: trg_check_booking
- Stored Procedure: sp_cancel_booking
- View: v_booking_details
- SELECT, INSERT, UPDATE ve DELETE işlemleri
- JOIN ve GROUP BY sorguları

## Kurulum ve Çalıştırma

1. Gerekli Python kütüphanelerini yükleyin:

```bash
pip install -r requirements.txt
```

2. MySQL Workbench üzerinde yeni kurulum için SQL dosyalarını
sırasıyla çalıştırın:

- 01_schema.sql
- 02_logic.sql
- 03_seed.sql

04_queries.sql dosyası örnek sorgular ve CRUD işlemleri içindir.

3. .env.example dosyasını .env olarak kopyalayın.
MySQL bağlantı bilgilerinizi girin.

SECRET_KEY oluşturmak için:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

4. Yönetici hesabı için bir şifre özeti oluşturun:

```bash
python -c "from getpass import getpass; from werkzeug.security import generate_password_hash; print(generate_password_hash(getpass('Sifre: ')))"
```

Oluşturulan şifre özetini MySQL'de kaydedin:

```sql
USE lab_booking;

UPDATE users
SET password_hash = 'BURAYA_OLUSTURULAN_HASH'
WHERE email = 'admin@example.com';
```

5. Uygulamayı başlatın:

```bash
python app.py
```

6. Tarayıcıda aşağıdaki adresi açın:

http://127.0.0.1:5000

## GitHub

https://github.com/abeer-a5/lab_booking

## Ders Bilgileri

BİLM-307 Veritabanı Yönetim Sistemleri

Final Projesi – Lab Booking
