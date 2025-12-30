import os
from datetime import datetime

# Application Settings
APP_NAME = "CCTV RTSP AI Attendance System"
APP_VERSION = "1.0.0"

# Database Settings
DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "attendance.db")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

# RTSP Settings
RTSP_CONNECTION_TIMEOUT = 120  # seconds (increased from 30 to avoid timeout on slow streams)
RTSP_RECONNECT_INTERVAL = 5   # seconds
MAX_RECONNECT_ATTEMPTS = 5    # increased from 3

# Video Streaming Settings
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30
JPEG_QUALITY = 80

# Face Detection Settings
CONFIDENCE_THRESHOLD = 0.5     # YOLOv8-Face works well with 0.5
FACE_DETECTION_MODEL = "yolov8"  # Using YOLOv8-Face (highest accuracy)
FACE_DISTANCE_THRESHOLD = 0.6

# Attendance Settings
ATTENDANCE_COOLDOWN = 5  # seconds - minimum time between marking same person
CONFIDENCE_MIN_THRESHOLD = 0.4

# Model Download Settings
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# Feature Flags
ENABLE_FACE_RECOGNITION = True
ENABLE_ATTENDANCE_AUTO_MARK = True
ENABLE_MULTIPLE_FACES = True
