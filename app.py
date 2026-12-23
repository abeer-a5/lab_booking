import os
import secrets
from datetime import date, datetime, time, timedelta
from functools import wraps

import pymysql
from flask import Flask, render_template, redirect, request, session, flash, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_connection

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError(".env dosyasında SECRET_KEY bulunmalıdır.")

# Form güvenliği
@app.before_request
def check_form():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        if not secrets.compare_digest(token, session["csrf_token"]):
            abort(400)

# Verileri listeleme
def query(sql, params=()):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    finally:
        connection.close()

# Ekleme, güncelleme ve silme
def execute(sql, params=()):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

# Kullanıcı ve yönetici yetki kontrolü
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect("/login")
        return function(*args, **kwargs)
    return wrapper

def admin_required(function):
    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            abort(403)
        return function(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect("/equipment" if session.get("user_id") else "/login")

# Kullanıcı girişi
@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect("/equipment")
    if request.method == "POST":
        users = query("""
            SELECT users.*, roles.role_name
            FROM users JOIN roles ON users.role_id = roles.role_id
            WHERE users.email = %s
        """, (request.form["email"].strip(),))
        user = users[0] if users else None
        try:
            valid = user and check_password_hash(user["password_hash"], request.form["password"])
        except ValueError:
            valid = False
        if valid:
            session.clear()
            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role_name"]
            return redirect("/equipment")
        flash("E-posta veya şifre yanlış.", "danger")
    return render_template("login.html")

# Yeni hesap her zaman öğrenci rolü alır
@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect("/equipment")
    if request.method == "POST":
        name = request.form["full_name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        if not name or len(name)>80 or "@" not in email or len(email)>100 or len(password)<8:
            flash("Bilgileri kontrol edin. Şifre en az 8 karakter olmalıdır.", "danger")
        else:
            try:
                execute("""
                    INSERT INTO users (full_name, email, password_hash, role_id)
                    SELECT %s, %s, %s, role_id FROM roles WHERE role_name = 'student'
                """, (name, email, generate_password_hash(password)))
                flash("Hesap oluşturuldu. Giriş yapabilirsiniz.", "success")
                return redirect("/login")
            except pymysql.IntegrityError:
                flash("Bu e-posta zaten kayıtlı.", "danger")
    return render_template("register.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")

# Takvimdeki süreyi yüzde olarak hesaplama
def segment(start, end, day_start, day_end, kind, label):
    start = max(start, day_start)
    end = min(end, day_end)
    if end <= start:
        return None
    total = (day_end - day_start).total_seconds()
    return {
        "left": (start-day_start).total_seconds()/total*100,
        "width": (end-start).total_seconds()/total*100,
        "kind": kind,
        "label": label,
        "title": start.strftime("%H:%M")+" - "+end.strftime("%H:%M")+" "+label
    }

# Cihazlar, sertifikalar, rezervasyonlar ve bakım zamanları
@app.route("/equipment")
@login_required
def equipment():
    today = date.today()
    try:
        day = date.fromisoformat(request.args.get("date", today.isoformat()))
    except ValueError:
        day = today
    lab_id = request.args.get("lab", type=int)
    day_start = datetime.combine(day, time(8))
    day_end = datetime.combine(day, time(20))
    labs = query("SELECT * FROM labs ORDER BY lab_name")
    devices = query("""
        SELECT equipment.*, labs.lab_name,
        EXISTS (SELECT 1 FROM certifications
          WHERE certifications.equipment_id = equipment.equipment_id
          AND certifications.user_id = %s) AS certified
        FROM equipment JOIN labs ON equipment.lab_id = labs.lab_id
        WHERE (%s IS NULL OR equipment.lab_id = %s)
        ORDER BY labs.lab_name, equipment.equipment_name
    """, (session["user_id"], lab_id, lab_id))
    reserved = query("""
        SELECT * FROM bookings WHERE status = 'confirmed'
        AND start_time < %s AND end_time > %s
    """, (day_end, day_start))
    maintenance = query("""
        SELECT * FROM maintenance_windows
        WHERE start_time < %s AND end_time > %s
    """, (day_end, day_start))
    groups = {}
    for device in devices:
        device["segments"] = []
        for booking in reserved:
            if booking["equipment_id"] == device["equipment_id"]:
                mine = booking["user_id"] == session["user_id"]
                block = segment(booking["start_time"], booking["end_time"],
                                day_start, day_end, "mine" if mine else "booked",
                                "Rezervasyonum" if mine else "Dolu")
                if block:
                    device["segments"].append(block)
        for window in maintenance:
            if window["equipment_id"] == device["equipment_id"]:
                block = segment(window["start_time"], window["end_time"],
                                day_start, day_end, "maint", "Bakım")
                if block:
                    device["segments"].append(block)
        groups.setdefault(device["lab_name"], []).append(device)
    return render_template("equipment.html", groups=groups, devices=devices, labs=labs,
                           day=day, today=today, lab_id=lab_id,
                           prev_day=day-timedelta(days=1), next_day=day+timedelta(days=1),
                           ticks=[{"left": (hour-8)/12*100, "label": f"{hour:02}:00"}
                                  for hour in range(8,21,2)])

# Rezervasyon tarih ve saat kontrolü
def booking_times():
    day = date.fromisoformat(request.form["date"])
    start = datetime.combine(day, time.fromisoformat(request.form["start"]))
    end = datetime.combine(day, time.fromisoformat(request.form["end"]))
    if start < datetime.now() or end <= start or start.time() < time(8) or end.time() > time(20):
        raise ValueError("Geçerli bir gelecek tarih ve 08:00–20:00 arası saat seçin.")
    return start, end

def booking_error(error):
    if isinstance(error, ValueError):
        return str(error)
    if error.args and error.args[0] == 1644:
        return str(error.args[-1])
    return "İşlem yapılamadı. Verileri kontrol edin."

# Yeni rezervasyon; Trigger MySQL'de çalışır
@app.route("/book", methods=["POST"])
@login_required
def book():
    day = request.form.get("date", "")
    try:
        start, end = booking_times()
        equipment_id = int(request.form["equipment_id"])
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                # Aynı cihaz için web üzerinden gelen işlemleri sırala
                cursor.execute("SELECT equipment_id FROM equipment WHERE equipment_id = %s FOR UPDATE", (equipment_id,))
                if not cursor.fetchone():
                    raise ValueError("Cihaz bulunamadı.")
                cursor.execute("""
                    INSERT INTO bookings (user_id, equipment_id, start_time, end_time)
                    VALUES (%s, %s, %s, %s)
                """, (session["user_id"], equipment_id, start, end))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
        flash("Rezervasyon oluşturuldu.", "success")
    except (ValueError, pymysql.MySQLError) as error:
        flash(booking_error(error), "danger")
    return redirect(url_for("equipment", date=day))

# Kullanıcının kendi rezervasyonları
@app.route("/bookings")
@login_required
def bookings():
    rows = query("""
        SELECT bookings.*, equipment.equipment_name, labs.lab_name
        FROM bookings JOIN equipment ON bookings.equipment_id = equipment.equipment_id
        JOIN labs ON equipment.lab_id = labs.lab_id
        WHERE bookings.user_id = %s
        ORDER BY bookings.start_time DESC
    """, (session["user_id"],))
    return render_template("bookings.html", bookings=rows, now=datetime.now())

# Saklı yordam ile iptal
@app.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT booking_id FROM bookings
                WHERE booking_id = %s AND user_id = %s
                AND status = 'confirmed' AND start_time > NOW() FOR UPDATE
            """, (booking_id, session["user_id"]))
            if not cursor.fetchone():
                raise ValueError("Bu rezervasyon iptal edilemez.")
            cursor.execute("CALL sp_cancel_booking(%s)", (booking_id,))
        connection.commit()
        flash("Rezervasyon iptal edildi.", "success")
    except (ValueError, pymysql.MySQLError) as error:
        connection.rollback()
        flash(booking_error(error), "danger")
    finally:
        connection.close()
    return redirect("/bookings")

# Saat değiştirme: eski kaydı iptal et, yeni kaydı ekle
# Yeni kayıt başarısızsa rollback eski rezervasyonu korur.
@app.route("/bookings/<int:booking_id>/edit", methods=["POST"])
@login_required
def edit_booking(booking_id):
    connection = get_connection()
    try:
        start, end = booking_times()
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT equipment_id FROM bookings
                WHERE booking_id = %s AND user_id = %s
                AND status = 'confirmed' AND start_time > NOW() FOR UPDATE
            """, (booking_id, session["user_id"]))
            old = cursor.fetchone()
            if not old:
                raise ValueError("Bu rezervasyon değiştirilemez.")
            cursor.execute("SELECT equipment_id FROM equipment WHERE equipment_id = %s FOR UPDATE", (old["equipment_id"],))
            cursor.fetchone()
            cursor.execute("""
                UPDATE bookings SET status = 'cancelled'
                WHERE booking_id = %s AND user_id = %s AND status = 'confirmed' AND start_time > NOW()
            """, (booking_id, session["user_id"]))
            if cursor.rowcount != 1:
                raise ValueError("Rezervasyon artık değiştirilemez.")
            cursor.execute("""
                INSERT INTO bookings (user_id, equipment_id, start_time, end_time)
                VALUES (%s, %s, %s, %s)
            """, (session["user_id"], old["equipment_id"], start, end))
        connection.commit()
        flash("Rezervasyon yeni saatlere taşındı.", "success")
    except (ValueError, pymysql.MySQLError) as error:
        connection.rollback()
        flash(booking_error(error), "danger")
    finally:
        connection.close()
    return redirect("/bookings")

# Yönetici paneli ve basit istatistikler
@app.route("/admin")
@admin_required
def admin():
    devices = query("""
        SELECT equipment.*, labs.lab_name FROM equipment
        JOIN labs ON equipment.lab_id = labs.lab_id ORDER BY equipment.equipment_id
    """)
    users = query("SELECT user_id, full_name, email FROM users ORDER BY full_name")
    labs = query("SELECT * FROM labs")
    certificates = query("""
        SELECT certifications.*, users.full_name, equipment.equipment_name
        FROM certifications JOIN users ON certifications.user_id = users.user_id
        JOIN equipment ON certifications.equipment_id = equipment.equipment_id
        ORDER BY users.full_name
    """)
    windows = query("""
        SELECT maintenance_windows.*, equipment.equipment_name
        FROM maintenance_windows JOIN equipment
        ON maintenance_windows.equipment_id = equipment.equipment_id ORDER BY start_time
    """)
    counts = query("SELECT status, COUNT(*) AS total FROM bookings GROUP BY status")
    booking_counts = {row["status"]: row["total"] for row in counts}
    details = query("SELECT * FROM v_booking_details ORDER BY start_time DESC")
    return render_template("admin.html", devices=devices, users=users, labs=labs,
                           certificates=certificates, windows=windows,
                           counts=booking_counts, details=details)

# Cihaz ekleme, düzenleme, silme (CRUD)
@app.route("/admin/equipment", methods=["POST"])
@admin_required
def admin_equipment():
    action = request.form["action"]
    try:
        if action == "delete":
            execute("DELETE FROM equipment WHERE equipment_id = %s", (request.form["equipment_id"],))
        else:
            name = request.form["equipment_name"].strip()
            serial = request.form["serial_no"].strip()
            status = request.form["status"]
            if not name or not serial or status not in ("active", "maintenance", "retired"):
                raise ValueError("Cihaz bilgilerini kontrol edin.")
            values = (request.form["lab_id"], name, serial, status)
            if action == "add":
                execute("""
                    INSERT INTO equipment (lab_id, equipment_name, serial_no, status)
                    VALUES (%s, %s, %s, %s)
                """, values)
            elif action == "update":
                execute("""
                    UPDATE equipment SET lab_id=%s, equipment_name=%s, serial_no=%s, status=%s
                    WHERE equipment_id=%s
                """, values+(request.form["equipment_id"],))
            else:
                abort(400)
        flash("Cihaz işlemi tamamlandı.", "success")
    except pymysql.IntegrityError:
        flash("Seri numarası tekrarlı veya cihaza bağlı rezervasyon var.", "danger")
    except (ValueError, pymysql.MySQLError) as error:
        flash(booking_error(error), "danger")
    return redirect(url_for("admin")+"#devices")

# Sertifika verme ve kaldırma
@app.route("/admin/certifications", methods=["POST"])
@admin_required
def admin_certifications():
    values = (request.form["user_id"], request.form["equipment_id"])
    try:
        if request.form["action"] == "add":
            execute("""
                INSERT INTO certifications (user_id, equipment_id, certified_at)
                VALUES (%s, %s, CURRENT_DATE)
            """, values)
        elif request.form["action"] == "delete":
            execute("DELETE FROM certifications WHERE user_id=%s AND equipment_id=%s", values)
        else:
            abort(400)
        flash("Sertifika işlemi tamamlandı.", "success")
    except pymysql.MySQLError:
        flash("Sertifika zaten kayıtlı veya bilgiler geçersiz.", "danger")
    return redirect(url_for("admin")+"#certifications")

# Bakım ekleme, güncelleme ve kaldırma
@app.route("/admin/maintenance", methods=["POST"])
@admin_required
def admin_maintenance():
    connection = get_connection()
    try:
        action = request.form["action"]
        equipment_id = int(request.form["equipment_id"])
        with connection.cursor() as cursor:
            cursor.execute("SELECT equipment_id FROM equipment WHERE equipment_id=%s FOR UPDATE", (equipment_id,))
            if not cursor.fetchone():
                raise ValueError("Cihaz bulunamadı.")
            if action == "delete":
                cursor.execute("DELETE FROM maintenance_windows WHERE equipment_id=%s AND window_no=%s",
                               (equipment_id, request.form["window_no"]))
            elif action in ("add", "update"):
                start = datetime.fromisoformat(request.form["start_time"])
                end = datetime.fromisoformat(request.form["end_time"])
                reason = request.form.get("reason", "").strip()
                if end <= start or len(reason)>200:
                    raise ValueError("Bakım bilgilerini kontrol edin.")
                # Mevcut rezervasyonları bozmamak için çakışan bakımı reddet
                cursor.execute("""
                    SELECT booking_id FROM bookings WHERE equipment_id=%s AND status='confirmed'
                    AND start_time < %s AND end_time > %s
                """, (equipment_id, end, start))
                if cursor.fetchone():
                    raise ValueError("Bu saatlerde rezervasyon var. Önce rezervasyonu düzenleyin.")
                if action == "add":
                    cursor.execute("SELECT COALESCE(MAX(window_no),0)+1 AS next_no FROM maintenance_windows WHERE equipment_id=%s", (equipment_id,))
                    window_no = cursor.fetchone()["next_no"]
                    cursor.execute("""
                        INSERT INTO maintenance_windows (equipment_id, window_no, start_time, end_time, reason)
                        VALUES (%s,%s,%s,%s,%s)
                    """, (equipment_id, window_no, start, end, reason))
                else:
                    cursor.execute("""
                        UPDATE maintenance_windows SET start_time=%s, end_time=%s, reason=%s
                        WHERE equipment_id=%s AND window_no=%s
                    """, (start, end, reason, equipment_id, request.form["window_no"]))
            else:
                abort(400)
        connection.commit()
        flash("Bakım işlemi tamamlandı.", "success")
    except (ValueError, pymysql.MySQLError) as error:
        connection.rollback()
        flash(booking_error(error), "danger")
    finally:
        connection.close()
    return redirect(url_for("admin")+"#maintenance")

if __name__ == "__main__":
    app.run(debug=True)
