import streamlit as st
import sys
import os
from pathlib import Path

# Add project root to path
project_root = str(Path(__file__).parent)
sys.path.insert(0, project_root)

# Compatibility shim for NumPy deprecations (some packages expect np.object, np.bool)
try:
    import numpy as _np
    if not hasattr(_np, 'object'):
        _np.object = object
    if not hasattr(_np, 'bool'):
        _np.bool = bool
except Exception:
    pass

# Suppress noisy deprecation warnings from third-party libs
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

from config.settings import *
from database.db_handler import AttendanceDatabase
from utils.rtsp_handler import RTSPStreamManager
from models.face_detector import FaceDetector
from models.face_recognizer import FaceRecognizer
from utils.attendance_tracker import AttendanceTracker

# Initialize database
db = AttendanceDatabase(DATABASE_PATH)

# Initialize session state
if 'stream_manager' not in st.session_state:
    st.session_state.stream_manager = RTSPStreamManager()

if 'face_detector' not in st.session_state:
    st.session_state.face_detector = FaceDetector()

if 'face_recognizer' not in st.session_state:
    st.session_state.face_recognizer = FaceRecognizer()
    st.session_state.face_recognizer.load_known_faces_from_db(db)

if 'attendance_tracker' not in st.session_state:
    st.session_state.attendance_tracker = AttendanceTracker()

if 'db' not in st.session_state:
    st.session_state.db = db

# Page configuration
st.set_page_config(
    page_title=APP_NAME,
    page_icon="📹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .status-online {
        color: #00CC00;
        font-weight: bold;
    }
    .status-offline {
        color: #CC0000;
        font-weight: bold;
    }
    .status-streaming {
        color: #0066CC;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("🎯 Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["Dashboard", "Camera Manager", "Live Stream", "Attendance Records", "Settings"]
)

# Sidebar info
st.sidebar.markdown("---")
st.sidebar.title("📊 System Info")
st.sidebar.metric("Total Cameras", len(st.session_state.db.get_all_cameras()))

# Import pages dynamically
if page == "Dashboard":
    from pages import dashboard
    dashboard.show()

elif page == "Camera Manager":
    from pages import camera_manager
    camera_manager.show()

elif page == "Live Stream":
    from pages import live_stream
    live_stream.show()

elif page == "Attendance Records":
    from pages import attendance_records
    attendance_records.show()

elif page == "Settings":
    from pages import settings
    settings.show()

elif page == "Debug":
    from pages import debug
    debug.show()

# Footer
st.markdown("---")
st.markdown(f"""
    <div style='text-align: center; color: gray; font-size: 12px;'>
    <p>{APP_NAME} v{APP_VERSION}</p>
    <p>Real-time Face Recognition & Auto Attendance System</p>
    </div>
    """, unsafe_allow_html=True)
