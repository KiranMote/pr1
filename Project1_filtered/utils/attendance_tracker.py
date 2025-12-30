import time
from datetime import datetime
from typing import Dict, Tuple, Optional
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AttendanceTracker:
    def __init__(self, cooldown_period: int = 5):
        """
        Initialize attendance tracker
        cooldown_period: Minimum seconds between marking same person from same camera
        """
        self.cooldown_period = cooldown_period
        self.last_marked = defaultdict(dict)  # {camera_id: {person_name: timestamp}}
        self.session_data = defaultdict(list)  # {camera_id: [records]}

    def can_mark_attendance(self, camera_id: int, person_name: str) -> bool:
        """Check if enough time has passed to mark attendance"""
        current_time = time.time()
        key = f"{camera_id}_{person_name}"
        
        if key in self.last_marked:
            time_diff = current_time - self.last_marked[key]
            if time_diff < self.cooldown_period:
                return False
        
        return True

    def mark_attendance(self, camera_id: int, person_name: str, 
                       confidence_score: float, db_handler) -> Tuple[bool, Optional[int]]:
        """
        Mark attendance in database
        Returns (success, attendance_id)
        """
        current_time = time.time()
        key = f"{camera_id}_{person_name}"
        
        try:
            # Record in database
            attendance_id = db_handler.mark_attendance(
                camera_id=camera_id,
                person_name=person_name,
                confidence_score=confidence_score
            )
            
            # Update last marked time
            self.last_marked[key] = current_time
            
            # Store in session
            self.session_data[camera_id].append({
                'person_name': person_name,
                'timestamp': datetime.now(),
                'confidence_score': confidence_score,
                'attendance_id': attendance_id
            })
            
            logger.info(f"[Camera {camera_id}] Marked attendance: {person_name} (Confidence: {confidence_score:.2f})")
            return True, attendance_id
            
        except Exception as e:
            logger.error(f"Error marking attendance: {e}")
            return False, None

    def get_session_summary(self, camera_id: int) -> Dict:
        """Get attendance summary for current session"""
        records = self.session_data.get(camera_id, [])
        
        unique_people = set()
        total_detections = 0
        avg_confidence = 0
        
        if records:
            unique_people = set(r['person_name'] for r in records)
            total_detections = len(records)
            avg_confidence = sum(r['confidence_score'] for r in records) / len(records)
        
        return {
            'camera_id': camera_id,
            'unique_people': len(unique_people),
            'total_detections': total_detections,
            'people_list': list(unique_people),
            'avg_confidence': avg_confidence,
            'records': records
        }

    def reset_session(self, camera_id: int):
        """Reset session data for camera"""
        if camera_id in self.session_data:
            del self.session_data[camera_id]

    def get_last_marked_time(self, camera_id: int, person_name: str) -> Optional[datetime]:
        """Get last time person was marked"""
        key = f"{camera_id}_{person_name}"
        if key in self.last_marked:
            return datetime.fromtimestamp(self.last_marked[key])
        return None
