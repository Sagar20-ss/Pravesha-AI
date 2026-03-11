import sqlite3
import os
from datetime import date

# ==============================
# DATABASE CONFIG
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "pravesha.db")


import sqlite3

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn



# ==============================
# INITIALIZE DATABASE
# ==============================
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # ---------- STUDENTS ----------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        bus_number TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ---------- DRIVERS ----------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        driver_id TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        bus_number TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ---------- ATTENDANCE ----------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        student_name TEXT NOT NULL,
        bus_number TEXT NOT NULL,
        status TEXT NOT NULL,
        date TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ---------- USERS ----------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'admin',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Default admin
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("admin", "admin123", "admin")
        )

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")


# ==============================
# STUDENT FUNCTIONS
# ==============================
def add_student(student_id, full_name, bus_number):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO students (student_id, full_name, bus_number)
            VALUES (?, ?, ?)
        """, (student_id, full_name, bus_number))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_all_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


# ==============================
# DRIVER FUNCTIONS
# ==============================
def add_driver(driver_id, full_name, bus_number):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO drivers (driver_id, full_name, bus_number)
            VALUES (?, ?, ?)
        """, (driver_id, full_name, bus_number))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_all_drivers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM drivers ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_driver(driver_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM drivers WHERE id = ?", (driver_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


# ==============================
# ATTENDANCE FUNCTIONS
# ==============================
def mark_attendance_by_student_id(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT full_name, bus_number FROM students WHERE student_id = ?",
        (student_id,)
    )
    student = cursor.fetchone()

    if not student:
        conn.close()
        return False

    today = date.today().isoformat()

    cursor.execute("""
        SELECT 1 FROM attendance
        WHERE student_id = ? AND date = ?
    """, (student_id, today))

    if cursor.fetchone():
        conn.close()
        return False

    cursor.execute("""
        INSERT INTO attendance
        (student_id, student_name, bus_number, status, date)
        VALUES (?, ?, ?, 'present', ?)
    """, (student_id, student["full_name"], student["bus_number"], today))

    conn.commit()
    conn.close()
    return True


def get_all_attendance():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT student_id, student_name, bus_number, status, date, timestamp
        FROM attendance
        ORDER BY timestamp DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


# ==============================
# SYSTEM STATS
# ==============================
def get_system_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM drivers")
    total_drivers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT bus_number) FROM students")
    active_buses = cursor.fetchone()[0] or 1

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE date = DATE('now') AND status = 'present'
    """)
    today_attendance = cursor.fetchone()[0]

    conn.close()

    return {
        "total_students": total_students,
        "total_drivers": total_drivers,
        "active_buses": active_buses,
        "today_attendance": today_attendance
    }


# ==============================
# RUN ONCE
# ==============================
if __name__ == "__main__":
    init_db()
    print("🎉 Database setup complete")
