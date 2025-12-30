import streamlit as st
import sys
from pathlib import Path
import cv2
import numpy as np
from utils.helpers import image_file_to_cv2, extract_face_rois, resize_frame
from config.settings import (
    RTSP_CONNECTION_TIMEOUT, RTSP_RECONNECT_INTERVAL, MAX_RECONNECT_ATTEMPTS,
    FRAME_WIDTH, FRAME_HEIGHT, FPS, JPEG_QUALITY, CONFIDENCE_THRESHOLD,
    FACE_DETECTION_MODEL, FACE_DISTANCE_THRESHOLD, ATTENDANCE_COOLDOWN, CONFIDENCE_MIN_THRESHOLD,
    ENABLE_FACE_RECOGNITION, ENABLE_ATTENDANCE_AUTO_MARK, ENABLE_MULTIPLE_FACES,
    DATABASE_PATH, DATA_DIR, MODELS_DIR, APP_NAME, APP_VERSION
)


def show():
    st.title("⚙️ Settings")
    
    db = st.session_state.db
    face_detector = st.session_state.face_detector
    face_recognizer = st.session_state.face_recognizer
    stream_manager = st.session_state.stream_manager
    
    # Tabs for different settings
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎥 RTSP Settings",
        "🎯 Face Detection",
        "👤 Face Recognition",
        "📝 Attendance"
    ])
    
    # RTSP Settings
    with tab1:
        st.subheader("RTSP Connection Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **RTSP Format:** `rtsp://username:password@ip:port/stream`
            
            **Current Settings:**
            - Connection Timeout: {RTSP_CONNECTION_TIMEOUT}s
            - Reconnect Interval: {RTSP_RECONNECT_INTERVAL}s
            - Max Reconnect Attempts: {MAX_RECONNECT_ATTEMPTS}
            """)
        
        with col2:
            st.info(f"""
            **Video Stream Settings:**
            - Frame Width: {FRAME_WIDTH}
            - Frame Height: {FRAME_HEIGHT}
            - Default FPS: {FPS}
            - JPEG Quality: {JPEG_QUALITY}
            """)
    
    # Face Detection Settings
    with tab2:
        st.subheader("Face Detection Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **Current Model:** {FACE_DETECTION_MODEL}
            
            **Settings:**
            - Confidence Threshold: {CONFIDENCE_THRESHOLD}
            - Multiple Faces: {"Enabled" if ENABLE_MULTIPLE_FACES else "Disabled"}
            """)
        
        with col2:
            device_info = face_detector.get_device_info()
            st.info(f"""
            **Device Information:**
            - Device: {device_info['device']}
            - CUDA Available: {device_info['cuda_available']}
            - Model Loaded: {device_info['model_loaded']}
            """)
        
        st.divider()
        
        if st.button("🔄 Reload Face Detection Model"):
            try:
                st.session_state.face_detector = face_detector.__class__()
                st.success("✅ Model reloaded successfully")
            except Exception as e:
                st.error(f"Error reloading model: {str(e)}")
    
    # Face Recognition Settings
    with tab3:
        st.subheader("Face Recognition Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **Recognition Settings:**
            - Minimum Confidence: {CONFIDENCE_MIN_THRESHOLD}
            - Face Distance Threshold: {FACE_DISTANCE_THRESHOLD}
            """)
        
        with col2:
            known_faces = face_recognizer.get_known_faces()
            st.info(f"""
            **Loaded Faces:**
            - Total Known Faces: {len(known_faces)}
            - Face Recognition: {"Enabled" if ENABLE_FACE_RECOGNITION else "Disabled"}
            """)
        
        st.divider()
        
        # Known faces management
        st.subheader("📁 Known Faces Management")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Reload from Database", use_container_width=True):
                try:
                    face_recognizer.clear_known_faces()
                    count = face_recognizer.load_known_faces_from_db(db)
                    st.success(f"✅ Loaded {count} known faces")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        with col2:
            if st.button("🗑️ Clear All Known Faces", use_container_width=True):
                try:
                    db.clear_all_known_faces()
                    face_recognizer.clear_known_faces()
                    st.success("✅ All known faces cleared from database and memory")
                except Exception as e:
                    st.error(f"Error clearing faces: {e}")
        
        if known_faces:
            st.info(f"**Loaded Faces:** {', '.join(known_faces.keys())}")

        # Quick enrollment: capture a face from a connected camera and add to known faces
        st.divider()
        st.subheader("➕ Enroll New Face (Camera or Upload)")
        cameras = db.get_all_cameras()
        cam_names = {c['id']: c['name'] for c in cameras} if cameras else {}

        person_name = st.text_input("Person Name", placeholder="e.g., John Doe", key="enroll_person_name")
        
        st.markdown("**Add images for this person (upload multiple for better accuracy):**")
        
        # Allow uploading multiple images
        uploaded_files = st.file_uploader(
            "Upload 1-5 clear frontal photos (JPG/PNG)",
            type=['jpg', 'jpeg', 'png'],
            accept_multiple_files=True,
            key="enroll_images"
        )
        
        if uploaded_files:
            st.info(f"📸 {len(uploaded_files)} image(s) selected. More images = better accuracy!")
            
            # Show previews
            cols = st.columns(min(3, len(uploaded_files)))
            for idx, ufile in enumerate(uploaded_files[:3]):
                with cols[idx % 3]:
                    st.image(ufile, caption=f"Image {idx+1}", use_column_width=True)
            
            if st.button("📥 Enroll with All Images", use_container_width=True):
                if not person_name:
                    st.error("Please enter a person name before enrolling.")
                else:
                    encodings = []
                    valid_count = 0
                    
                    with st.spinner("Processing images and extracting face encodings..."):
                        for idx, ufile in enumerate(uploaded_files):
                            try:
                                # Convert uploaded file to image
                                img = image_file_to_cv2(ufile)
                                if img is None:
                                    st.warning(f"⚠️ Image {idx+1}: Failed to read")
                                    continue
                                
                                # Detect faces
                                detections = face_detector.detect_faces(img)
                                if not detections:
                                    st.warning(f"⚠️ Image {idx+1}: No face detected")
                                    continue
                                
                                # Use largest face
                                x, y, w, h, conf = max(detections, key=lambda d: d[2] * d[3])
                                face_roi = img[y:y+h, x:x+w]
                                
                                # Get encoding
                                encoding = face_recognizer.get_face_encoding(face_roi)
                                if encoding is None:
                                    st.warning(f"⚠️ Image {idx+1}: Failed to compute face encoding")
                                    continue
                                
                                encodings.append(encoding)
                                valid_count += 1
                                st.success(f"✅ Image {idx+1}: Face detected and encoded")
                            
                            except Exception as e:
                                st.warning(f"⚠️ Image {idx+1}: Error - {str(e)}")
                                continue
                    
                    if valid_count == 0:
                        st.error("❌ No valid face encodings extracted. Try clearer photos with frontal faces.")
                    else:
                        # Average the encodings
                        try:
                            averaged_encoding = np.mean(encodings, axis=0).astype(np.float32)
                            norm = np.linalg.norm(averaged_encoding)
                            if norm > 0:
                                averaged_encoding = averaged_encoding / norm
                            
                            # Store in database
                            enc_bytes = averaged_encoding.tobytes()
                            db.add_known_face(person_name, enc_bytes)
                            
                            # Reload recognizer
                            face_recognizer.clear_known_faces()
                            face_recognizer.load_known_faces_from_db(db)
                            
                            st.success(f"✅ Enrolled {person_name} with {valid_count} image(s)! Accuracy improved with multiple samples.")
                        except Exception as e:
                            st.error(f"Error saving enrollment: {e}")
    
    # Attendance Settings
    with tab4:
        st.subheader("Attendance Tracking Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **Cooldown Settings:**
            - Attendance Cooldown: {ATTENDANCE_COOLDOWN}s
            (Minimum time between marking same person)
            
            **Feature Flags:**
            - Auto-Attendance: {"Enabled" if ENABLE_ATTENDANCE_AUTO_MARK else "Disabled"}
            """)
        
        with col2:
            st.info(f"""
            **Database Location:**
            `{DATABASE_PATH}`
            
            **Data Directory:**
            `{DATA_DIR}`
            """)
        
        st.divider()
        
        # Attendance tracking options
        st.subheader("⏱️ Tracking Options")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 View Database Statistics", use_container_width=True):
                cameras = db.get_all_cameras()
                total_records = len(db.get_attendance_records())
                
                stats = {
                    'Total Cameras': len(cameras),
                    'Total Attendance Records': total_records,
                    'Active Cameras': sum(1 for c in cameras if c['is_active']),
                }
                
                for key, value in stats.items():
                    st.metric(key, value)
        
        with col2:
            if st.button("🧹 Clear Old Records (>90 days)", use_container_width=True):
                # Note: This would require implementing a method in db_handler
                st.info("Feature to be implemented: Automatic cleanup of old records")
    
    st.markdown("---")
    
    # System Information
    st.subheader("ℹ️ System Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("App Version", APP_VERSION)
    
    with col2:
        st.metric("App Name", APP_NAME)
    
    with col3:
        import torch
        st.metric("PyTorch Version", torch.__version__)
    
    st.info("""
    **Notes:**
    - All settings are persistent and stored in the database
    - Face detection model is loaded on startup
    - RTSP connections are managed per camera
    - Attendance records include confidence scores for quality assurance
    """)
