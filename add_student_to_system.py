import face_recognition
import cv2
import os
import pickle

# ---------- CONFIG ----------
ENCODING_FILE = "encodings/students.pkl"
STUDENT_IMAGE_DIR = "student_images"
# ----------------------------

os.makedirs("encodings", exist_ok=True)
os.makedirs(STUDENT_IMAGE_DIR, exist_ok=True)

# ---------- INPUT ----------
usn = input("Enter Student USN: ").strip()
name = input("Enter Student Name: ").strip()

print("📷 Opening camera. Press 'q' to capture image...")

cap = cv2.VideoCapture(0)

face_encoding = None

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Camera error")
        break

    cv2.imshow("Capture Student Face", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_locations(rgb)

        if len(faces) == 0:
            print("❌ No face detected. Try again.")
            continue

        face_encoding = face_recognition.face_encodings(rgb, faces)[0]

        # Save image
        image_path = os.path.join(STUDENT_IMAGE_DIR, f"{usn}.jpg")
        cv2.imwrite(image_path, frame)

        print("✅ Face captured")
        break

cap.release()
cv2.destroyAllWindows()

if face_encoding is None:
    print("❌ Face encoding failed")
    exit()

# ---------- LOAD OR CREATE DB ----------
if os.path.exists(ENCODING_FILE):
    with open(ENCODING_FILE, "rb") as f:
        data = pickle.load(f)
else:
    data = {"encodings": [], "names": []}

# ---------- SAVE ----------
data["encodings"].append(face_encoding)
data["names"].append(usn)

with open(ENCODING_FILE, "wb") as f:
    pickle.dump(data, f)

print(f"✅ Added {name} ({usn}) to face database")
