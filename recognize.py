import cv2
import face_recognition
import pickle
from database import mark_attendance_by_student_id
import state


def recognize_student_from_frame():
    ENCODINGS_PATH = "encodings/students.pkl"

    # Load encodings
    with open(ENCODINGS_PATH, "rb") as f:
        data = pickle.load(f)

    video_capture = cv2.VideoCapture(0)
    print("Starting live recognition. Press 'q' to exit.")

    already_marked = set()  # avoid duplicate attendance

    while True:
        ret, frame = video_capture.read()
        if not ret:
            break

        rgb_frame = frame[:, :, ::-1]

        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(
                data["encodings"], face_encoding, tolerance=0.5
            )

            name = "Unknown"

            if True in matches:
                match_index = matches.index(True)
                name = data["names"][match_index]

                # update shared state
                state.recognized_student = name

                # mark attendance once
                if name not in already_marked:
                    mark_attendance_by_student_id(name)
                    already_marked.add(name)

            cv2.putText(
                frame,
                name,
                (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )

        cv2.imshow("Attendance", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    video_capture.release()
    cv2.destroyAllWindows()
