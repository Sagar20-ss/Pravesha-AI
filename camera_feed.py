import cv2
import face_recognition
import os

# Load known student encodings
known_encodings = []
known_names = []

students_folder = "student_images"  # Make sure your student pictures are here

for file in os.listdir(students_folder):
    if file.endswith((".jpg", ".png")):
        img_path = os.path.join(students_folder, file)
        img = face_recognition.load_image_file(img_path)
        encoding_list = face_recognition.face_encodings(img)
        if encoding_list:  # make sure face exists
            encoding = encoding_list[0]
            known_encodings.append(encoding)
            known_names.append(os.path.splitext(file)[0])  # file name as student name

# Open webcam
cap = None

def generate_frames():
    global cap
    if cap is None:
        cap = cv2.VideoCapture(0)

        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for face_encoding, face_location in zip(face_encodings, face_locations):
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            name = "Unknown"
            if True in matches:
                first_match_index = matches.index(True)
                name = known_names[first_match_index]

            # Scale back face locations
            top, right, bottom, left = [v * 4 for v in face_location]
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        # Yield frame in streaming format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
