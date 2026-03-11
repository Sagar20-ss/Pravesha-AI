import cv2
import os
import time

# Load Haar Cascade (already comes with OpenCV)
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

SAVE_DIR = "static/uploads/captured_faces"
os.makedirs(SAVE_DIR, exist_ok=True)

def generate_frames():
    camera = cv2.VideoCapture(0)
    last_capture_time = 0

    while True:
        success, frame = camera.read()
        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        current_time = time.time()

        for (x, y, w, h) in faces:
            # draw rectangle
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)

            # auto capture (1 image per second max)
            if current_time - last_capture_time > 1:
                face_img = frame[y:y+h, x:x+w]
                filename = f"{int(current_time)}.jpg"
                cv2.imwrite(os.path.join(SAVE_DIR, filename), face_img)
                last_capture_time = current_time

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    camera.release()
