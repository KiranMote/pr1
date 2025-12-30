import cv2
import numpy as np
from datetime import datetime
import base64
from io import BytesIO
from PIL import Image
import logging
from typing import Optional, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def frame_to_base64(frame: np.ndarray, quality: int = 80) -> str:
    """Convert frame to base64 string for web display"""
    try:
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
        frame_b64 = base64.b64encode(buffer).decode('utf-8')
        return frame_b64
    except Exception as e:
        logger.error(f"Error converting frame to base64: {e}")
        return ""


def frame_to_bytes(frame: np.ndarray, quality: int = 80) -> bytes:
    """Convert frame to JPEG bytes"""
    try:
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
        return buffer.tobytes()
    except Exception as e:
        logger.error(f"Error converting frame to bytes: {e}")
        return b""


def resize_frame(frame: np.ndarray, width: int = 640, height: int = 480) -> np.ndarray:
    """Resize frame maintaining aspect ratio"""
    if frame is None:
        return None
    
    h, w = frame.shape[:2]
    aspect_ratio = w / h
    
    # Calculate new dimensions
    if width / height > aspect_ratio:
        new_w = int(height * aspect_ratio)
        new_h = height
    else:
        new_w = width
        new_h = int(width / aspect_ratio)
    
    return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)


def add_timestamp_to_frame(frame: np.ndarray, timestamp: datetime = None) -> np.ndarray:
    """Add timestamp text to frame"""
    if frame is None:
        return None
    
    if timestamp is None:
        timestamp = datetime.now()
    
    text = timestamp.strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(frame, text, (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    return frame


def draw_status_badge(frame: np.ndarray, status: str = "STREAMING") -> np.ndarray:
    """Draw status badge on frame"""
    if frame is None:
        return None
    
    h, w = frame.shape[:2]
    
    # Status colors
    colors = {
        'STREAMING': (0, 255, 0),
        'PAUSED': (0, 165, 255),
        'ERROR': (0, 0, 255)
    }
    
    color = colors.get(status, (128, 128, 128))
    
    # Draw badge
    cv2.rectangle(frame, (w - 180, 10), (w - 10, 50), color, -1)
    cv2.putText(frame, status, (w - 170, 35),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    return frame


def get_human_readable_time(seconds: float) -> str:
    """Convert seconds to readable format"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        return f"{int(seconds / 60)}m {int(seconds % 60)}s"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"


def calculate_iou(box1: tuple, box2: tuple) -> float:
    """Calculate Intersection over Union for two boxes"""
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2
    
    # Calculate intersection
    x_left = max(x1_min, x2_min)
    y_top = max(y1_min, y2_min)
    x_right = min(x1_max, x2_max)
    y_bottom = min(y1_max, y2_max)
    
    if x_right < x_left or y_bottom < y_top:
        return 0.0
    
    intersection_area = (x_right - x_left) * (y_bottom - y_top)
    
    # Calculate union
    box1_area = (x1_max - x1_min) * (y1_max - y1_min)
    box2_area = (x2_max - x2_min) * (y2_max - y2_min)
    union_area = box1_area + box2_area - intersection_area
    
    return intersection_area / union_area if union_area > 0 else 0


def format_attendance_record(record: dict) -> dict:
    """Format attendance record for display"""
    return {
        'ID': record.get('id'),
        'Camera': record.get('camera_name'),
        'Person': record.get('person_name'),
        'Time': record.get('timestamp'),
        'Confidence': f"{record.get('confidence_score', 0):.2%}",
    }


def validate_rtsp_url(rtsp_url: str) -> bool:
    """Validate RTSP URL format"""
    return rtsp_url.startswith('rtsp://') or rtsp_url.startswith('rtsps://')


def log_action(action: str, details: str = ""):
    """Log user actions"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {action}"
    if details:
        log_message += f" - {details}"
    logger.info(log_message)


def image_file_to_cv2(uploaded_file) -> Optional[np.ndarray]:
    """Convert an uploaded file (Streamlit) to an OpenCV BGR image"""
    try:
        image = Image.open(uploaded_file).convert('RGB')
        img_np = np.array(image)
        # Convert RGB PIL -> BGR OpenCV
        img_cv = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
        return img_cv
    except Exception as e:
        logger.error(f"Error converting uploaded image to cv2: {e}")
        return None


def extract_face_rois(frame: np.ndarray, detections: list) -> list:
    """Given a frame and detections list [(x,y,w,h,conf), ...], return list of (roi, bbox, conf)

    Returns faces sorted by area (largest first).
    """
    faces = []
    if frame is None or detections is None:
        return faces

    h_frame, w_frame = frame.shape[:2]
    for det in detections:
        try:
            x, y, w, h, conf = det
            # Clamp coordinates
            x1 = max(0, int(x))
            y1 = max(0, int(y))
            x2 = min(w_frame, int(x + w))
            y2 = min(h_frame, int(y + h))
            if x2 <= x1 or y2 <= y1:
                continue
            roi = frame[y1:y2, x1:x2]
            area = (x2 - x1) * (y2 - y1)
            faces.append({'roi': roi, 'bbox': (x1, y1, x2, y2), 'conf': conf, 'area': area})
        except Exception:
            continue

    # Sort by area descending
    faces.sort(key=lambda f: f['area'], reverse=True)
    return faces
