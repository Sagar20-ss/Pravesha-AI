import face_recognition
import os
import pickle

DATASET_DIR = "dataset"
ENCODINGS_PATH = "encodings/students.pkl"

known_encodings = []
known_names = []

os.makedirs("encodings", exist_ok=True)

for student_id in os.listdir(DATASET_DIR):
    student_folder = os.path.join(DATASET_DIR, student_id)

    if not os.path.isdir(student_folder):
        continue

    for img_name in os.listdir(student_folder):
        img_path = os.path.join(student_folder, img_name)

        image = face_recognition.load_image_file(img_path)
        encodings = face_recognition.face_encodings(image)

        if encodings:
            known_encodings.append(encodings[0])
            known_names.append(student_id)
            print(f"Encoded: {student_id}")
        else:
            print(f"No face found in {img_path}")

data = {
    "encodings": known_encodings,
    "names": known_names
}

with open(ENCODINGS_PATH, "wb") as f:
    pickle.dump(data, f)

print("Encoding complete!")
