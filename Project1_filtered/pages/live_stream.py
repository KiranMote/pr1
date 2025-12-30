import streamlit as st
import cv2
import numpy as np
import threading
import time
import sys
from pathlib import Path
from datetime import datetime

project_root = str(Path(__file__).parent.parent)
sys.path.insert(0, project_root)

from config.settings import *
from utils.helpers import add_timestamp_to_frame, draw_status_badge, frame_to_bytes
from utils.attendance_tracker import AttendanceTracker


def show():
    st.title("📡 Live Stream")
    
    db = st.session_state.db
    stream_manager = st.session_state.stream_manager
    face_detector = st.session_state.face_detector
    face_recognizer = st.session_state.face_recognizer
    attendance_tracker = st.session_state.attendance_tracker
    
    cameras = db.get_all_cameras()
    
    if not cameras:
        st.warning("No cameras configured. Please add a camera in Camera Manager.")
        return
    
    # Camera selection
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        camera_names = {cam['id']: cam['name'] for cam in cameras}
        selected_camera_id = st.selectbox(
            "Select Camera",
            options=list(camera_names.keys()),
            format_func=lambda x: camera_names[x]
        )
    
    # Use camera setting as default for auto-attendance when available
    default_camera = db.get_camera(selected_camera_id)
    with col2:
        face_detection_enabled = st.checkbox("🎯 Face Detection", value=True)
    
    with col3:
        auto_default = bool(default_camera.get('auto_attendance', False)) if default_camera else False
        auto_attendance_enabled = st.checkbox("📝 Auto-Attendance", value=auto_default)
    
    # Stream display area
    stream_placeholder = st.empty()
    info_placeholder = st.empty()
    
    # Connect to selected camera
    selected_camera = db.get_camera(selected_camera_id)
    
    if selected_camera:
        camera_obj = stream_manager.get_camera(selected_camera_id)
        
        if not camera_obj:
            # Create new camera object
            camera_obj = stream_manager.add_camera(
                selected_camera_id,
                selected_camera['name'],
                selected_camera['rtsp_url'].replace('rtsp://', '').replace('/h264', ''),
                selected_camera.get('username'),
                selected_camera.get('password'),
                selected_camera.get('port', 1945)
            )
        
        # Connection status
        if not camera_obj.is_connected:
            with st.spinner(f"Connecting to {selected_camera['name']}..."):
                connected = camera_obj.connect()
                if connected:
                    st.success(f"✅ Connected to {selected_camera['name']}")
                    db.update_camera_status(selected_camera_id, 'streaming')
                else:
                    st.error(f"❌ Failed to connect to {selected_camera['name']}")
                    db.update_camera_status(selected_camera_id, 'offline', 'Connection failed')
                    return
        
        # Start streaming
        detected_faces = []
        detected_people = []
        
        while True:
            try:
                # Get frame
                frame = camera_obj.get_frame()
                
                if frame is None:
                    stream_placeholder.error("No frame received from camera")
                    break
                
                # frame counter is maintained by the camera object to survive reruns
                # local increments are unnecessary; use camera_obj.frame_count for display
                
                # Resize for processing
                display_frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
                
                # Add timestamp
                display_frame = add_timestamp_to_frame(display_frame)
                
                # Face detection
                if face_detection_enabled:
                    detections = face_detector.detect_faces(display_frame)
                    
                    if detections:
                        # Draw detections
                        for x, y, w, h, conf in detections:
                            cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                            cv2.putText(display_frame, f"Face {conf:.2f}", (x, y - 5),
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                            
                            # Face recognition
                            face_roi = frame[y:y+h, x:x+w]
                            person_name, confidence = face_recognizer.recognize_face(
                                face_roi,
                                face_recognizer.get_known_faces()
                            )
                            
                            if person_name and confidence > CONFIDENCE_MIN_THRESHOLD:
                                # Mark attendance if enabled and cooldown passed
                                if auto_attendance_enabled:
                                    if attendance_tracker.can_mark_attendance(selected_camera_id, person_name):
                                        success, attendance_id = attendance_tracker.mark_attendance(
                                            selected_camera_id, person_name, confidence, st.session_state.db
                                        )
                                        if success:
                                            st.success(f"✅ Marked attendance: {person_name}")
                                detected_people.append((person_name, confidence))
                            
                            detected_faces.append((x, y, w, h, conf))
                
                # Draw status badge
                display_frame = draw_status_badge(display_frame, "STREAMING")
                
                # Convert to RGB for display
                display_frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                
                # Display stream
                stream_placeholder.image(display_frame_rgb, use_column_width=True)
                
                # Display info
                with info_placeholder.container():
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Frame Count", camera_obj.frame_count)
                    
                    with col2:
                        st.metric("Detected Faces", len(detections) if face_detection_enabled else 0)
                    
                    with col3:
                        unique_people = len(set(p[0] for p in detected_people)) if detected_people else 0
                        st.metric("People Detected", unique_people)
                    
                    with col4:
                        session_summary = attendance_tracker.get_session_summary(selected_camera_id)
                        st.metric("Total Marked", session_summary['total_detections'])
                
                # Update frame rate
                time.sleep(1 / selected_camera.get('fps', 30))
                
            except Exception as e:
                stream_placeholder.error(f"Stream error: {str(e)}")
                break
    
    # Stop stream on page change
    if st.button("Stop Stream"):
        if camera_obj:
            camera_obj.disconnect()
        st.info("Stream stopped")
