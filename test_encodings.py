import os
import face_recognition

UPLOAD_DIR = "static/uploads"

known_encodings = []
known_files = []

for file in os.listdir(UPLOAD_DIR):
    if file.lower().endswith((".jpg", ".png", ".jpeg")):
        path = os.path.join(UPLOAD_DIR, file)
        print("Loading:", path)

        image = face_recognition.load_image_file(path)
        encodings = face_recognition.face_encodings(image)

        print("Faces found:", len(encodings))

        if len(encodings) > 0:
            known_encodings.append(encodings[0])
            known_files.append(file)

print("\nTOTAL ENCODINGS:", len(known_encodings))
print("FILES USED:", known_files)
