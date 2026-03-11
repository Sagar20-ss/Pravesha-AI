from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, Response, jsonify, send_file
)
import sqlite3
import os
import cv2
import face_recognition
from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import get_db_connection
import traceback
import numpy as np
import winsound
import threading
import time
import pandas as pd


DB_NAME = os.path.join(os.path.dirname(__file__), "pravesha.db")
DB_PATH = "pravesha.db"

def init_camera():
    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cam

camera = init_camera()

last_alert_time = 0

def play_alert_async():
    global last_alert_time
    if time.time() - last_alert_time > 3:
        last_alert_time = time.time()
        threading.Thread(
            target=winsound.Beep,
            args=(1000, 300),  # frequency, duration
            daemon=True
        ).start()



def get_db():
    conn = sqlite3.connect(DB_NAME, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn



# ---------------- APP CONFIG ----------------
app = Flask(__name__)
app.secret_key = "supersecretkey"

DB_NAME = "pravesha.db"
UPLOAD_FOLDER = "static/uploads/student_faces"
STUDENTS_DIR = "static/uploads/student_faces"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STUDENTS_DIR, exist_ok=True)

recognized_students = set()

conn = sqlite3.connect(DB_NAME, check_same_thread=False)

# ---------------- GLOBALS ----------------
camera = None
camera_active = False

KNOWN_FACE_ENCODINGS = []
KNOWN_FACE_IDS = []

recognized_students = set()
live_attendance = []
unauthorized_logged = set()

KNOWN_FACE_NAMES = KNOWN_FACE_IDS.copy()  # simple mapping of IDs to names


last_alert_time = 0

recognized_today = set()
recognized_students = set()   # names only


# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect("pravesha.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usn TEXT UNIQUE,
            name TEXT,
            father_name TEXT,
            phone TEXT,
            email TEXT,
            branch TEXT,
            bus_number TEXT,
            picture TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS drivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            name TEXT,
            phone TEXT,
            email TEXT,
            bus_number TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name INTEGER,
             bus_number TEXT,
            date TEXT,
            time TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

def create_attendance_table():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            bus_number TEXT,
            date TEXT,
            time TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

create_attendance_table()


# ---------------- LOAD STUDENT FACES ----------------

def load_student_faces():
    global KNOWN_FACE_ENCODINGS, KNOWN_FACE_IDS

    KNOWN_FACE_ENCODINGS = []
    KNOWN_FACE_IDS = []

    if not os.path.exists(STUDENTS_DIR):
        print(f"[ERROR] Folder not found: {STUDENTS_DIR}")
        return

    for file in os.listdir(STUDENTS_DIR):
        if not file.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        path = os.path.join(STUDENTS_DIR, file)

        try:
            print(f"[INFO] Loading: {file}")

            image = face_recognition.load_image_file(path)

            # Detect faces
            locations = face_recognition.face_locations(image, model="hog")
            print(f"    Faces found: {len(locations)}")

            # 🚨 STRICT RULE: exactly ONE face per image
            if len(locations) != 1:
                print("    ⚠️ Skipped (image must contain exactly ONE face)")
                continue

            encodings = face_recognition.face_encodings(image, locations)

            if len(encodings) != 1:
                print("    ⚠️ Encoding failed")
                continue

            # Use filename as ID or name
            raw_name = os.path.splitext(file)[0]
            student_name = raw_name.replace("_", " ").replace("-", " ").title()

            KNOWN_FACE_ENCODINGS.append(encodings[0])
            KNOWN_FACE_IDS.append(student_name)

            print(f"    ✅ Loaded: {student_name}")

        except Exception as e:
            print(f"    ❌ Skipped {file}: {e}")

    print(f"\n[INFO] TOTAL KNOWN FACES LOADED: {len(KNOWN_FACE_ENCODINGS)}\n")


load_student_faces()

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        if role == "admin":
            if username == "admin" and password == "admin123":
                session["admin"] = True
                return redirect(url_for("admin_dashboard"))
            flash("Invalid admin credentials")

        if role == "driver":
            conn = sqlite3.connect(DB_NAME)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute("SELECT * FROM drivers WHERE username=?", (username,))
            driver = c.fetchone()
            conn.close()

            if driver and check_password_hash(driver["password"], password):
                session["driver_id"] = driver["id"]
                return redirect(url_for("driver_dashboard"))
            flash("Invalid driver credentials")

    return render_template("login.html")

# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # ---- COUNTS ----
    total_students = cursor.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_drivers = cursor.execute(
        "SELECT COUNT(*) FROM drivers"
    ).fetchone()[0]

    total_buses = cursor.execute(
        "SELECT COUNT(DISTINCT bus_number) FROM drivers"
    ).fetchone()[0]

    total_attendance = cursor.execute(
        "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    # ---- FETCH DATA ----
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("SELECT * FROM drivers")
    drivers = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        students=students,
        drivers=drivers,
        total_students=total_students,
        total_drivers=total_drivers,
        total_buses=total_buses,
        total_attendance=total_attendance
    )


# ---------------- DRIVER DASHBOARD -------------------------

@app.route("/driver/dashboard")
def driver_dashboard():
    from datetime import date

    if "driver_id" not in session:
        return redirect(url_for("login"))

    driver_id = session["driver_id"]
    selected_date = request.args.get("date", date.today().isoformat())

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Get driver
    c.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,))
    driver = c.fetchone()
    if not driver:
        conn.close()
        return redirect(url_for("login"))

    bus_number = driver["bus_number"]

    # Total students in bus
    c.execute(
        "SELECT COUNT(*) FROM students WHERE bus_number = ?",
        (bus_number,)
    )
    total_students = c.fetchone()[0]

    # Authorized (Present)
    c.execute("""
        SELECT COUNT(DISTINCT student_id)
        FROM attendance
        WHERE date = ?
          AND bus_number = ?
          AND status = 'Authorized'
    """, (selected_date, bus_number))
    today_present = c.fetchone()[0]

    # Unauthorized
    c.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE date = ?
          AND bus_number = ?
          AND status = 'Unauthorized'
    """, (selected_date, bus_number))
    unauthorized_count = c.fetchone()[0]

    # Attendance list
    c.execute("""
    SELECT
        student_id,
        student_name,
        status,
        date,
        time
    FROM attendance
    WHERE date = ?
      AND bus_number = ?
    ORDER BY time DESC
""", (selected_date, bus_number))

    attendance_rows = c.fetchall()

    conn.close()

    return render_template(
        "driver_dashboard.html",
        driver_name=driver["name"],
        bus_number=bus_number,
        total_students=total_students,
        today_present=today_present,
        unauthorized_count=unauthorized_count,
        attendance_rows=attendance_rows,
        selected_date=selected_date
    )


from datetime import date

@app.route("/driver/attendance/export")
def export_driver_attendance():
    from datetime import date

    if "driver_id" not in session:
        return redirect(url_for("login"))

    selected_date = request.args.get("date", date.today().isoformat())
    driver_id = session["driver_id"]

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # ✅ Get driver's bus number
    c.execute("SELECT bus_number FROM drivers WHERE id=?", (driver_id,))
    driver = c.fetchone()
    if not driver:
        conn.close()
        return redirect(url_for("driver_dashboard"))

    bus_number = driver["bus_number"]

    # ✅ Correct query
    query = """
        SELECT
            a.student_name AS "Student Name",
            a.status AS "Status",
            a.date AS "Date",
            a.time AS "Time"
        FROM attendance a
        WHERE a.date = ?
          AND a.bus_number = ?
        ORDER BY a.time ASC
    """

    df = pd.read_sql_query(
        query,
        conn,
        params=(selected_date, bus_number)
    )

    conn.close()

    file_path = f"driver_attendance_{bus_number}_{selected_date}.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)



# ------------------------------

import sqlite3
from datetime import datetime

db_lock = threading.Lock()
recognized_today = set()  # keep track to prevent duplicates


def mark_attendance(student_name, bus_number, status="Present"):
    from datetime import date, datetime

    conn = get_db()
    c = conn.cursor()

    today = date.today().isoformat()
    now_time = datetime.now().strftime("%H:%M:%S")

    c.execute("""
        SELECT 1 FROM attendance
        WHERE student_name=? AND date=?
    """, (student_name, today))

    if not c.fetchone():
        c.execute("""
            INSERT INTO attendance
            (studebt_id, student_name, bus_number, date, time, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, student_name, bus_number, today, now_time, status))
        conn.commit()

    conn.close()





# --------------------------
# Driver recognized route
# --------------------------

@app.route("/driver/recognized")
def recognized_persons():
    if "driver_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT bus_number FROM drivers WHERE id=?", (session["driver_id"],))
    bus_number = c.fetchone()["bus_number"]

    # 🔒 COPY SET (VERY IMPORTANT)
    safe_list = list(recognized_students)

    for name in safe_list:
        mark_attendance(name, bus_number, "Present")

    today = date.today().isoformat()
    c.execute("""
        SELECT student_name, bus_number, time
        FROM attendance
        WHERE date=?
        ORDER BY time DESC
    """, (today,))

    recognized_list = c.fetchall()
    conn.close()

    return render_template(
        "recognized.html",
        recognized_list=recognized_list,
        today=today
    )







# -------------------- ATTENDANCE --------------------
@app.route("/admin/attendance")
def admin_attendance():
    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    selected_date = request.args.get("date")
    if selected_date:
        c.execute("""
            SELECT student_id, student_name, bus_number, status, date, time
            FROM attendance
            WHERE date = ?
            ORDER BY date DESC, time DESC
        """, (selected_date,))
    else:
        c.execute("""
            SELECT student_id, student_name, bus_number, status, date, time
            FROM attendance
            ORDER BY date DESC, time DESC
        """)

    attendance_rows = c.fetchall()
    conn.close()

    return render_template("attendance.html", attendance=attendance_rows, selected_date=selected_date)


# -------------------- ADD STUDENT --------------------
@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if not session.get("admin"):
        return redirect(url_for("login"))

    if request.method == "POST":
        picture = request.files["picture"]
        pic_name = picture.filename
        pic_path = os.path.join(UPLOAD_FOLDER, pic_name)
        picture.save(pic_path)

        data = (
            request.form["usn"],
            request.form["name"],
            request.form["father_name"],
            request.form["phone"],
            request.form["email"],
            request.form["branch"],
            request.form["bus_number"],
            pic_name
        )

        conn = sqlite3.connect("pravesha.db")
        c = conn.cursor()
        try:
            c.execute("""
                INSERT INTO students
                (usn, name, father_name, phone, email, branch, bus_number, picture)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, data)
            conn.commit()
            flash("Student added successfully", "success")
        except sqlite3.IntegrityError:
            flash("USN already exists", "error")
        conn.close()

        return redirect(url_for("add_student"))

    conn = sqlite3.connect("pravesha.db")
    c = conn.cursor()
    c.execute("SELECT DISTINCT bus_number FROM drivers")
    buses = c.fetchall()
    conn.close()

    return render_template("add_student.html", buses=buses)

# -------------------- ADD DRIVER --------------------
@app.route("/add_driver", methods=["GET", "POST"])
def add_driver():
    if not session.get("admin"):
        return redirect(url_for("login"))

    if request.method == "POST":
        hashed_pw = generate_password_hash(request.form["password"])

        conn = sqlite3.connect("pravesha.db")
        c = conn.cursor()
        c.execute("""
            INSERT INTO drivers (username, password, name, phone, email, bus_number)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            request.form["username"],
            hashed_pw,
            request.form["name"],
            request.form["phone"],
            request.form["email"],
            request.form["bus_number"]
        ))
        conn.commit()
        conn.close()
        flash("Driver added successfully", "success")
        return redirect(url_for("add_driver"))

    return render_template("add_driver.html")



#-----------------EDIT STUDENT-----------------------------
@app.route("/admin/edit-student/<int:student_id>", methods=["GET", "POST"])
def admin_edit_student(student_id):
    import os
    from werkzeug.utils import secure_filename

    conn = sqlite3.connect("pravesha.db")
    c = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        father_name = request.form["father_name"]
        phone = request.form["phone"]
        email = request.form["email"]
        branch = request.form["branch"]
        bus_number = request.form["bus_number"]
        bus = request.form["bus"]

        picture_file = request.files.get("picture")
        picture_name = None

        if picture_file and picture_file.filename != "":
            picture_name = secure_filename(picture_file.filename)
            upload_path = os.path.join("static/uploads", picture_name)
            picture_file.save(upload_path)

            c.execute("""
                UPDATE students
                SET name=?, father_name=?, phone=?, email=?, branch=?, bus_number=?, bus=?, picture=?
                WHERE id=?
            """, (name, father_name, phone, email, branch, bus_number, bus, picture_name, student_id))
        else:
            c.execute("""
                UPDATE students
                SET name=?, father_name=?, phone=?, email=?, branch=?, bus_number=?, bus=?
                WHERE id=?
            """, (name, father_name, phone, email, branch, bus_number, bus, student_id))

        conn.commit()
        conn.close()
        return redirect(url_for("admin_dashboard"))

    # GET request
    c.execute("""
        SELECT usn, name, father_name, phone, email, branch, bus_number, picture, bus
        FROM students WHERE id=?
    """, (student_id,))
    student = c.fetchone()
    conn.close()

    return render_template("edit_student.html", student=student)



# -------------------- EDIT DRIVER --------------------
@app.route("/edit_driver/<username>", methods=["GET", "POST"])
def edit_driver(username):
    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("pravesha.db")
    c = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        bus_number = request.form["bus_number"]

        c.execute("""
            UPDATE drivers
            SET name=?, phone=?, email=?, bus_number=?
            WHERE username=?
        """, (name, phone, email, bus_number, username))

        conn.commit()
        conn.close()
        flash("Driver updated successfully", "success")
        return redirect(url_for("admin_dashboard"))

    c.execute("""
        SELECT username, name, phone, email, bus_number
        FROM drivers WHERE username=?
    """, (username,))
    driver = c.fetchone()
    conn.close()

    return render_template("edit_driver.html", driver=driver)

# -------------------- DELETE STUDENT --------------------
@app.route("/delete_student/<usn>")
def delete_student(usn):
    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("pravesha.db")
    c = conn.cursor()
    c.execute("DELETE FROM students WHERE usn=?", (usn,))
    conn.commit()
    conn.close()

    flash("Student deleted successfully", "success")
    return redirect(url_for("admin_dashboard"))

# -------------------- DELETE DRIVER --------------------
@app.route("/delete_driver/<int:driver_id>")
def delete_driver(driver_id):
    conn = sqlite3.connect("pravesha.db")
    c = conn.cursor()

    c.execute("DELETE FROM drivers WHERE id = ?", (driver_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))


# ---------------- CAMERA STREAM ----------------
SAVE_DIR = "static/uploads/student_faces"
os.makedirs(SAVE_DIR, exist_ok=True)


def generate_frames():
    global camera, camera_active

    frame_count = 0
    last_results = []
    last_alert_time = 0

    while True:
        try:
            if camera is None or not camera.isOpened():
                camera = init_camera()
                continue

            success, frame = camera.read()
            if not success:
                continue

            display = frame.copy()
            frame_count += 1

            # 🔁 Run detection every 5 frames
            if camera_active and frame_count % 5 == 0:
                new_results = []

                # 🔽 Resize for speed
                small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

                locations = face_recognition.face_locations(rgb_small, model="hog")
                encodings = face_recognition.face_encodings(rgb_small, locations)

                for loc, encoding in zip(locations, encodings):
                    top, right, bottom, left = loc
                    top *= 4
                    right *= 4
                    bottom *= 4
                    left *= 4

                    # 🔴 DEFAULT = UNKNOWN
                    name = "Unknown"
                    color = (0, 0, 255)
                    confidence = 0
                    is_known = False

                    # ✅ Compare with known faces (if any)
                    if KNOWN_FACE_ENCODINGS:
                        distances = face_recognition.face_distance(
                            KNOWN_FACE_ENCODINGS, encoding
                        )

                        best = np.argmin(distances)
                        best_distance = distances[best]
                        confidence = int((1 - best_distance) * 100)

                        if best_distance < 0.6:
                            name = KNOWN_FACE_IDS[best]
                            color = (0, 255, 0)
                            is_known = True
                             
                            # ✅ STEP 3: REAL-TIME ATTENDANCE MARKING
                            if name not in recognized_students:
                                recognized_students.add(name)

                                try:
                                    mark_attendance(
                                        student_id=student_id,        # or actual ID if you store separately
                                        student_name=name,
                                        bus_number=session.get("bus_number", "B1"),
                                        status="Present"
                                    )
                                    print(f"[ATTENDANCE] Marked Present: {name}")
                                except Exception as e:
                                    print("Attendance error:", e)

                    # 🔔 ALERT for UNKNOWN (once per second)
                    if not is_known:
                        now = time.time()
                        if now - last_alert_time > 1:
                            play_alert_async()
                            last_alert_time = now

                    new_results.append(
                        (top, right, bottom, left, name, color, confidence)
                    )

                # ✅ Persist results between frames
                last_results = new_results

            # 🎨 ALWAYS draw boxes
            for top, right, bottom, left, name, color, confidence in last_results:
                cv2.rectangle(display, (left, top), (right, bottom), color, 2)
                cv2.putText(
                    display,
                    f"{name} ({confidence}%)",
                    (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

            ret, buffer = cv2.imencode(".jpg", display)
            frame = buffer.tobytes()

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
            )

        except Exception as e:
            print("Camera stream error:", e)
            continue

    cap.release()



def face_confidence(distance, threshold=0.6):
    range_val = (1.0 - threshold)
    linear_val = (1.0 - distance) / (range_val * 2.0)
    confidence = max(0, min(1, linear_val))
    return round(confidence * 100, 2)


@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/start_recognition", methods=["POST"])
def start_recognition():
    global camera_active
    camera_active = True
    return jsonify({"status": "started"})

@app.route("/recognized_students")
def recognized_students_api():
    return jsonify(list(recognized_students))

@app.route("/reload_faces")
def reload_faces():
    load_student_faces()
    return jsonify({
        "faces_loaded": len(KNOWN_FACE_ENCODINGS)
    })


@app.route("/stop_recognition", methods=["POST"])
def stop_recognition():
    global camera_active
    camera_active = False
    return jsonify({"status": "stopped"})

@app.route("/stop_camera")
def stop_camera():
    global camera
    if camera:
        camera.release()
    return "Camera stopped"





def recognize_face(face_encoding):
    if not KNOWN_FACE_ENCODINGS:
        return None, 0.0

    distances = face_recognition.face_distance(KNOWN_FACE_ENCODINGS, face_encoding)
    best_index = np.argmin(distances)
    confidence = 1 - distances[best_index]

    if confidence >= 0.3:  # 30% threshold
        return best_index, confidence
    else:
        return None, confidence

def handle_frame(frame, bus_number="Bus1"):
    # Detect faces in frame
    face_locations = face_recognition.face_locations(frame)
    face_encodings = face_recognition.face_encodings(frame, face_locations)

    for face_encoding in face_encodings:
        best_index, confidence = recognize_face(face_encoding)
        if best_index is not None:
            student_id = KNOWN_FACE_IDS[best_index]
            student_name = KNOWN_FACE_NAMES[best_index]
            mark_attendance(student_id, student_name, bus_number, "Present")




#-----------------API STUDENT DETAILS------------------

@app.route("/student/<student_id>")
def student_details(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, department, photo_path
        FROM students WHERE id=?
    """, (student_id,))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return jsonify({})

    return jsonify({
        "id": row["id"],
        "name": row["name"],
        "department": row["department"],
        "photo": row["photo_path"]
    })

#@app.route("/live_attendance")
#def live_attendance_api():
    #return jsonify(live_attendance)

@app.route("/detected_students")
def detected_students():
    return jsonify(list(recognized_students))


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
