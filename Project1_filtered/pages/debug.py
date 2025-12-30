import streamlit as st
import cv2
import numpy as np
import sys
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
sys.path.insert(0, project_root)

from config.settings import *


def show():
    st.title("🔧 Debug & Diagnostics")
    
    db = st.session_state.db
    stream_manager = st.session_state.stream_manager
    face_detector = st.session_state.face_detector
    face_recognizer = st.session_state.face_recognizer
    
    st.markdown("## System Status")
    
    # Face Detector Status
    col1, col2, col3 = st.columns(3)
    with col1:
        detector_info = face_detector.get_device_info()
        st.metric("Face Detector", detector_info.get('model_type', 'none'))
    with col2:
        st.metric("Model Loaded", "✅" if detector_info.get('model_loaded') else "❌")
    with col3:
        known_faces = face_recognizer.get_known_faces()
        st.metric("Known Faces", len(known_faces))
    
    st.markdown("---")
    st.markdown("## Test Face Detection")
    
    cameras = db.get_all_cameras()
    if cameras:
        cam_names = {c['id']: c['name'] for c in cameras}
        selected_cam = st.selectbox("Select Camera", options=list(cam_names.keys()), format_func=lambda x: cam_names[x])
        
        if st.button("📸 Capture & Test Detection"):
            cam_obj = stream_manager.get_camera(selected_cam)
            if not cam_obj or not cam_obj.is_connected:
                st.error("Camera not connected. Connect it first from Camera Manager or Live Stream.")
            else:
                frame = cam_obj.get_current_frame()
                if frame is None:
                    st.error("No frame available from camera.")
                else:
                    # Show original frame
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("Original Frame")
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        st.image(frame_rgb, use_column_width=True)
                    
                    # Detect faces
                    detections = face_detector.detect_faces(frame)
                    
                    with col2:
                        st.subheader(f"Detections: {len(detections)}")
                        if detections:
                            # Draw detections
                            frame_copy = frame.copy()
                            for idx, (x, y, w, h, conf) in enumerate(detections):
                                cv2.rectangle(frame_copy, (x, y), (x + w, y + h), (0, 255, 0), 2)
                                cv2.putText(frame_copy, f"{conf:.2f}", (x, y - 5),
                                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                            
                            frame_rgb = cv2.cvtColor(frame_copy, cv2.COLOR_BGR2RGB)
                            st.image(frame_rgb, use_column_width=True)
                            
                            # List detections
                            st.success(f"✅ Found {len(detections)} face(s)")
                            for idx, (x, y, w, h, conf) in enumerate(detections):
                                st.write(f"Face {idx+1}: confidence={conf:.2f}, size={w}x{h}")
                        else:
                            st.warning("⚠️ No faces detected. Try better lighting or moving closer to camera.")
    else:
        st.info("No cameras configured. Add a camera in Camera Manager.")
    
    st.markdown("---")
    st.markdown("## Troubleshooting Guide")
    
    with st.expander("❓ Face Detection Not Working"):
        st.write("""
        **Possible causes:**
        1. **Poor lighting** - Ensure good lighting on your face
        2. **Distance** - Move closer to camera (within 2 meters recommended)
        3. **Angle** - Face should be frontal, not profile
        4. **Camera resolution** - Ensure camera is streaming proper video
        5. **Model** - Currently using: """ + detector_info.get('model_type', 'unknown') + """
        
        **Solutions:**
        - Improve lighting (use natural light or bright room)
        - Ensure face is clearly visible and frontal
        - Check camera connection in Camera Manager
        - Use "Capture & Test Detection" above to debug
        """)
    
    with st.expander("❓ Attendance Not Increasing"):
        st.write("""
        **Requirements for attendance to increase:**
        1. ✅ **Face must be detected** - Use test above to confirm
        2. ✅ **Face must match a known face** - Enroll your face in Settings first
        3. ✅ **Auto-Attendance must be enabled** - Check Live Stream page
        4. ✅ **Confidence threshold met** - Confidence > """ + str(CONFIDENCE_MIN_THRESHOLD) + """
        5. ✅ **Cooldown period passed** - Can't mark same person twice in """ + str(ATTENDANCE_COOLDOWN) + """s
        
        **Debug steps:**
        1. Go to "Test Face Detection" above
        2. Confirm faces are being detected
        3. Check if known faces are loaded (see "Known Faces" metric)
        4. Enroll your face via Settings if not done
        5. Try Live Stream with Auto-Attendance enabled
        """)
    
    with st.expander("❓ How to Enroll Faces"):
        st.write("""
        **Option 1: Upload Image (Recommended)**
        1. Settings → Face Recognition → "Enroll New Face (Camera or Upload)"
        2. Click "Or upload an image to enroll"
        3. Select a clear photo of your face (frontal, good lighting)
        4. Enter your name
        5. Click "📥 Enroll Selected Face"
        
        **Option 2: Camera Capture**
        1. Settings → Face Recognition → "Enroll New Face (Camera or Upload)"
        2. Select camera from dropdown
        3. Position your face in front of camera (frontal, good lighting)
        4. Enter your name
        5. Click "📸 Capture & Enroll"
        6. Select the best face from thumbnails
        7. Click "📥 Enroll Selected Face"
        
        **Tips:**
        - Use good lighting (natural light works best)
        - Face should be frontal (looking straight at camera)
        - Face should fill most of the frame
        - Avoid glasses/masks if possible
        """)
    
    with st.expander("📊 System Configuration"):
        st.write(f"""
        **Confidence Settings:**
        - Detection Threshold: {CONFIDENCE_THRESHOLD}
        - Recognition Threshold: {CONFIDENCE_MIN_THRESHOLD}
        - Face Distance Threshold: {FACE_DISTANCE_THRESHOLD}
        
        **Attendance Settings:**
        - Cooldown Period: {ATTENDANCE_COOLDOWN}s
        
        **RTSP Settings:**
        - Connection Timeout: {RTSP_CONNECTION_TIMEOUT}s
        - Reconnect Interval: {RTSP_RECONNECT_INTERVAL}s
        - Max Reconnect Attempts: {MAX_RECONNECT_ATTEMPTS}
        
        **Video Settings:**
        - Frame Size: {FRAME_WIDTH}x{FRAME_HEIGHT}
        - FPS: {FPS}
        - JPEG Quality: {JPEG_QUALITY}
        """)
