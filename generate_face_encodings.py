import face_recognition
import pickle
import os

STUDENT_IMAGES_DIR = "images/students"
ENCODINGS_FILE = "face_encodings.pkl"

# Dictionary to store encodings
face_encodings_dict = {}

# Loop through each student folder
for usn in os.listdir(STUDENT_IMAGES_DIR):
    student_folder = os.path.join(STUDENT_IMAGES_DIR, usn)
    if not os.path.isdir(student_folder):
        continue

    encodings = []
    for img_file in os.listdir(student_folder):
        img_path = os.path.join(student_folder, img_file)
        image = face_recognition.load_image_file(img_path)
        face_locations = face_recognition.face_locations(image)
        if len(face_locations) == 0:
            print(f"⚠️ No face found in {img_path}")
            continue
        encoding = face_recognition.face_encodings(image, known_face_locations=face_locations)[0]
        encodings.append(encoding)

    if encodings:
        face_encodings_dict[usn] = encodings
        print(f"✅ Encodings saved for {usn}")

# Save all encodings to a .pkl file
with open(ENCODINGS_FILE, "wb") as f:
    pickle.dump(face_encodings_dict, f)

print(f"🎯 All face encodings updated in {ENCODINGS_FILE}")
