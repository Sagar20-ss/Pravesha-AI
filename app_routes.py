from flask import Response
from camera_feed import generate_frames
from app import app   # OK to keep if this file only defines EXTRA routes

# Camera streaming route ONLY
@app.route('/driver_camera')
def driver_camera():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )
