import streamlit as st
import pandas as pd
import sys
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
sys.path.insert(0, project_root)

from config.settings import *


def show():
    st.title("📹 Camera Manager")
    
    db = st.session_state.db
    stream_manager = st.session_state.stream_manager
    
    # Tab layout
    tab1, tab2, tab3 = st.tabs(["➕ Add Camera", "📋 My Cameras", "⚙️ Edit Camera"])
    
    # Tab 1: Add Camera
    with tab1:
        st.subheader("Add New RTSP Camera")
        
        with st.form("add_camera_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                camera_name = st.text_input("Camera Name", placeholder="e.g., Office Camera 1")
                ip_address = st.text_input("IP Address", placeholder="e.g., 192.168.1.100")
                port = st.number_input("Port", value=1945, min_value=1, max_value=65535)
            
            with col2:
                username = st.text_input("Username", value="kiran", placeholder="RTSP Username")
                password = st.text_input("Password", value="143800", type="password", placeholder="RTSP Password")
                fps = st.number_input("FPS", value=30, min_value=1, max_value=60)
            
            auto_attendance = st.checkbox("Enable Auto-Attendance", value=False)
            
            submit_btn = st.form_submit_button("✅ Add Camera", use_container_width=True)
            
            if submit_btn:
                if not camera_name or not ip_address:
                    st.error("Camera name and IP address are required")
                else:
                    try:
                        rtsp_url = f"rtsp://{username}:{password}@{ip_address}:{port}/h264"
                        
                        camera_id = db.add_camera(
                            name=camera_name,
                            rtsp_url=rtsp_url,
                            username=username,
                            password=password,
                            port=port,
                            fps=fps
                        )
                        
                        # Update auto-attendance setting
                        db.update_camera(camera_id, auto_attendance=auto_attendance)
                        
                        # Try to connect
                        stream_manager.add_camera(
                            camera_id, camera_name, ip_address,
                            username, password, port
                        )
                        
                        st.success(f"✅ Camera '{camera_name}' added successfully!")
                        st.info(f"Camera ID: {camera_id}")
                        
                    except ValueError as e:
                        st.error(f"Error: {str(e)}")
                    except Exception as e:
                        st.error(f"Error adding camera: {str(e)}")
    
    # Tab 2: View Cameras
    with tab2:
        st.subheader("Configured Cameras")
        
        cameras = db.get_all_cameras()
        
        if cameras:
            for camera in cameras:
                with st.expander(f"📹 {camera['name']}", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Camera ID:** {camera['id']}")
                        st.write(f"**RTSP URL:** `{camera['rtsp_url']}`")
                        st.write(f"**Port:** {camera.get('port', 'N/A')}")
                        st.write(f"**FPS:** {camera.get('fps', 'N/A')}")
                        st.write(f"**Status:** {camera['is_active'] and '✅ Active' or '❌ Inactive'}")
                        st.write(f"**Auto-Attendance:** {camera['auto_attendance'] and '✅ Enabled' or '❌ Disabled'}")
                        st.write(f"**Created:** {camera.get('created_at', 'N/A')}")
                    
                    with col2:
                        if st.button("🔗 Connect", key=f"connect_{camera['id']}", use_container_width=True):
                            try:
                                success = stream_manager.connect_camera(camera['id'])
                                if success:
                                    db.update_camera_status(camera['id'], 'streaming')
                                    st.success("Connected!")
                                else:
                                    db.update_camera_status(camera['id'], 'offline', 'Connection failed')
                                    st.error("Connection failed")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                        
                        if st.button("❌ Delete", key=f"delete_{camera['id']}", use_container_width=True):
                            db.delete_camera(camera['id'])
                            stream_manager.remove_camera(camera['id'])
                            st.success("Camera deleted!")
                            st.rerun()
        else:
            st.info("No cameras configured. Add a camera in the 'Add Camera' tab.")
    
    # Tab 3: Edit Camera
    with tab3:
        st.subheader("Edit Camera Settings")
        
        cameras = db.get_all_cameras()
        if cameras:
            camera_names = {cam['id']: cam['name'] for cam in cameras}
            selected_camera_id = st.selectbox(
                "Select Camera",
                options=list(camera_names.keys()),
                format_func=lambda x: camera_names[x]
            )
            
            selected_camera = db.get_camera(selected_camera_id)
            
            if selected_camera:
                with st.form("edit_camera_form"):
                    new_name = st.text_input("Camera Name", value=selected_camera.get('name', ''))
                    new_fps = st.number_input("FPS", value=selected_camera.get('fps', 30), min_value=1, max_value=60)
                    new_auto_attendance = st.checkbox(
                        "Enable Auto-Attendance",
                        value=bool(selected_camera.get('auto_attendance', False))
                    )
                    new_is_active = st.checkbox(
                        "Active",
                        value=bool(selected_camera.get('is_active', True))
                    )
                    
                    submit_edit = st.form_submit_button("💾 Update", use_container_width=True)
                    
                    if submit_edit:
                        try:
                            db.update_camera(
                                selected_camera_id,
                                name=new_name,
                                fps=new_fps,
                                auto_attendance=new_auto_attendance,
                                is_active=new_is_active
                            )
                            st.success("✅ Camera settings updated!")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
        else:
            st.info("No cameras to edit.")
