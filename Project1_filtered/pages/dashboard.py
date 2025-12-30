import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
sys.path.insert(0, project_root)

from config.settings import *


def show():
    st.title("📊 Dashboard")
    
    db = st.session_state.db
    
    # Get data
    cameras = db.get_all_cameras()
    all_statuses = db.get_all_camera_statuses()
    
    # Create columns for KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Cameras", len(cameras))
    
    with col2:
        online_count = sum(1 for s in all_statuses if s.get('status') == 'streaming')
        st.metric("Online Cameras", online_count)
    
    with col3:
        attendance_today = db.get_attendance_records(
            start_date=datetime.now().date().isoformat()
        )
        st.metric("Attendances Today", len(attendance_today))
    
    with col4:
        unique_people = len(set(r['person_name'] for r in attendance_today))
        st.metric("Unique People Today", unique_people)
    
    st.markdown("---")
    
    # Camera status section
    st.subheader("📹 Camera Status")
    
    if cameras:
        status_data = []
        for camera in cameras:
            status = next((s for s in all_statuses if s['camera_id'] == camera['id']), {})
            status_data.append({
                'Camera Name': camera['name'],
                'Status': status.get('status', 'unknown').upper(),
                'Port': camera.get('port'),
                'FPS': camera.get('fps'),
                'Auto-Attendance': '✅' if camera.get('auto_attendance') else '❌',
                'Last Updated': status.get('updated_at', 'N/A')
            })
        
        df_status = pd.DataFrame(status_data)
        st.dataframe(df_status, use_container_width=True, hide_index=True)
    else:
        st.info("No cameras configured. Go to Camera Manager to add cameras.")
    
    st.markdown("---")
    
    # Attendance chart
    st.subheader("📈 Attendance Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily attendance count
        last_7_days = [
            (datetime.now() - timedelta(days=i)).date().isoformat()
            for i in range(6, -1, -1)
        ]
        
        daily_counts = []
        for date in last_7_days:
            count = len(db.get_attendance_records(start_date=date, end_date=date))
            daily_counts.append(count)
        
        fig = go.Figure(data=go.Bar(x=last_7_days, y=daily_counts))
        fig.update_layout(
            title="Daily Attendance Count (Last 7 Days)",
            xaxis_title="Date",
            yaxis_title="Count",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Attendance by camera
        if cameras:
            camera_counts = {}
            for camera in cameras:
                count = len(db.get_attendance_records(camera_id=camera['id']))
                camera_counts[camera['name']] = count
            
            if camera_counts:
                fig = go.Figure(data=go.Pie(
                    labels=list(camera_counts.keys()),
                    values=list(camera_counts.values())
                ))
                fig.update_layout(
                    title="Attendance Distribution by Camera",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Recent attendance
    st.subheader("🕐 Recent Attendance Records")
    
    recent = db.get_attendance_records()[:10]
    if recent:
        df_recent = pd.DataFrame([
            {
                'Camera': r['camera_name'],
                'Person': r['person_name'],
                'Time': r['timestamp'],
                'Confidence': f"{r.get('confidence_score', 0):.1%}"
            }
            for r in recent
        ])
        st.dataframe(df_recent, use_container_width=True, hide_index=True)
    else:
        st.info("No attendance records yet.")
