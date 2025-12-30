import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
sys.path.insert(0, project_root)

from config.settings import *


def show():
    st.title("📊 Attendance Records")
    
    db = st.session_state.db
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    cameras = db.get_all_cameras()
    camera_names = {cam['id']: cam['name'] for cam in cameras}
    
    with col1:
        selected_camera = st.selectbox(
            "Filter by Camera",
            options=[None] + list(camera_names.keys()),
            format_func=lambda x: "All Cameras" if x is None else camera_names.get(x, "Unknown")
        )
    
    with col2:
        start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=7))
    
    with col3:
        end_date = st.date_input("End Date", value=datetime.now())
    
    with col4:
        person_filter = st.text_input("Filter by Person Name", placeholder="Leave empty for all")
    
    # Get records
    records = db.get_attendance_records(
        camera_id=selected_camera,
        person_name=person_filter if person_filter else None,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat()
    )
    
    st.markdown("---")
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Records", len(records))
    
    with col2:
        unique_people = len(set(r['person_name'] for r in records)) if records else 0
        st.metric("Unique People", unique_people)
    
    with col3:
        avg_confidence = sum(r.get('confidence_score', 0) for r in records) / len(records) if records else 0
        st.metric("Avg Confidence", f"{avg_confidence:.1%}")
    
    with col4:
        st.metric("Date Range", f"{(end_date - start_date).days + 1} days")
    
    st.markdown("---")
    
    # Display records
    if records:
        # Convert to DataFrame for better display
        df_records = pd.DataFrame([
            {
                'Camera': r.get('camera_name', 'Unknown'),
                'Person': r.get('person_name', 'Unknown'),
                'Timestamp': r.get('timestamp', ''),
                'Confidence': f"{r.get('confidence_score', 0):.1%}",
                'ID': r.get('id')
            }
            for r in records
        ])
        
        # Display table
        st.dataframe(df_records, use_container_width=True, hide_index=True)
        
        # Download CSV
        csv = df_records.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"attendance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        st.markdown("---")
        
        # Summary by person
        st.subheader("📋 Summary by Person")
        
        person_summary = {}
        for record in records:
            person = record['person_name']
            if person not in person_summary:
                person_summary[person] = {
                    'count': 0,
                    'avg_confidence': [],
                    'first_time': record['timestamp'],
                    'last_time': record['timestamp']
                }
            person_summary[person]['count'] += 1
            person_summary[person]['avg_confidence'].append(record.get('confidence_score', 0))
            person_summary[person]['last_time'] = record['timestamp']
        
        summary_data = []
        for person, data in person_summary.items():
            summary_data.append({
                'Person': person,
                'Attendances': data['count'],
                'Avg Confidence': f"{sum(data['avg_confidence']) / len(data['avg_confidence']):.1%}",
                'First Time': data['first_time'],
                'Last Time': data['last_time']
            })
        
        df_summary = pd.DataFrame(summary_data)
        df_summary = df_summary.sort_values('Attendances', ascending=False)
        st.dataframe(df_summary, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Summary by camera
        st.subheader("📹 Summary by Camera")
        
        camera_summary = {}
        for record in records:
            camera = record['camera_name']
            if camera not in camera_summary:
                camera_summary[camera] = {'count': 0, 'unique_people': set()}
            camera_summary[camera]['count'] += 1
            camera_summary[camera]['unique_people'].add(record['person_name'])
        
        camera_data = []
        for camera, data in camera_summary.items():
            camera_data.append({
                'Camera': camera,
                'Total Records': data['count'],
                'Unique People': len(data['unique_people'])
            })
        
        df_camera_summary = pd.DataFrame(camera_data)
        st.dataframe(df_camera_summary, use_container_width=True, hide_index=True)
        
    else:
        st.info("No attendance records found for the selected filters.")
