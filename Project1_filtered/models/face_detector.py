import cv2
import numpy as np
from typing import List, Tuple, Optional
from config.settings import *
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import YOLOv8 from ultralytics
try:
    from ultralytics import YOLO
    YOLOV8_AVAILABLE = True
except ImportError:
    YOLOV8_AVAILABLE = False
    logger.warning("YOLOv8 not available, will try alternatives")

# Fallback: Try MediaPipe
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logger.warning("MediaPipe not available")


class FaceDetector:
    def __init__(self, model_name: str = "yolov8"):
        """Initialize face detector using YOLOv8 (preferred), MediaPipe, or cascade fallback"""
        self.model_type = None
        self.detector = None
        self.mp_face_detection = None
        self.yolo_model = None
        
        # Try YOLOv8 first (preferred - most accurate for this use case)
        if YOLOV8_AVAILABLE:
            try:
                logger.info("Loading YOLOv8 Face Detection model...")
                # Use YOLOv8m-face (medium accuracy/speed balance)
                # The model will auto-download on first use from Ultralytics
                self.yolo_model = YOLO('yolov8m-face.pt')
                self.model_type = 'yolov8'
                logger.info("✅ YOLOv8 Face Detection model loaded successfully")
            except Exception as e:
                logger.warning(f"YOLOv8 initialization failed: {e}, trying alternatives...")
                self.yolo_model = None
        
        # Fallback to MediaPipe (if YOLOv8 fails)
        if self.model_type is None and MEDIAPIPE_AVAILABLE:
            try:
                logger.info("Loading MediaPipe Face Detection model...")
                self.mp_face_detection = mp.solutions.face_detection.FaceDetection(
                    model_selection=0,  # 0=short-range (2m), 1=full-range (5m)
                    min_detection_confidence=CONFIDENCE_THRESHOLD
                )
                self.model_type = 'mediapipe'
                logger.info("✅ MediaPipe Face Detection model loaded successfully")
            except Exception as e:
                logger.warning(f"MediaPipe initialization failed: {e}, using cascade fallback...")
        
        # Final fallback: OpenCV cascade classifier
        if self.model_type is None:
            try:
                logger.info("Loading OpenCV Cascade Classifier...")
                self.detector = cv2.CascadeClassifier(
                    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                )
                self.model_type = 'cascade'
                logger.info("⚠️  Using OpenCV Cascade Classifier (lowest accuracy)")
            except Exception as e2:
                logger.error(f"Failed to load any face detector: {e2}")
                self.model_type = None

    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int, float]]:
        """
        Detect faces in frame
        Returns list of (x, y, w, h, confidence)
        """
        if frame is None or frame.size == 0:
            return []

        try:
            faces = []
            
            if self.model_type == 'yolov8' and self.yolo_model is not None:
                # YOLOv8 Face Detection (highest accuracy)
                try:
                    # Run inference with verbose=False to reduce log spam
                    results = self.yolo_model(frame, verbose=False, conf=CONFIDENCE_THRESHOLD)
                    
                    if results and len(results) > 0:
                        # Extract bounding boxes from results
                        for result in results:
                            if result.boxes is not None and len(result.boxes) > 0:
                                boxes_data = result.boxes.data.cpu().numpy()
                                for box in boxes_data:
                                    x1, y1, x2, y2, conf, cls = box[:6]
                                    x, y = int(x1), int(y1)
                                    w, h = int(x2 - x1), int(y2 - y1)
                                    conf = float(conf)
                                    
                                    if w > 0 and h > 0 and conf > CONFIDENCE_THRESHOLD:
                                        faces.append((x, y, w, h, conf))
                except Exception as e:
                    logger.debug(f"YOLOv8 inference error: {e}, trying fallback...")
            
            if not faces and self.model_type == 'mediapipe' and self.mp_face_detection is not None:
                # MediaPipe Face Detection (good accuracy, no external downloads)
                try:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    results = self.mp_face_detection.process(rgb_frame)
                    
                    if results.detections:
                        h, w, _ = frame.shape
                        for detection in results.detections:
                            bbox = detection.location_data.relative_bounding_box
                            x = int(bbox.xmin * w)
                            y = int(bbox.ymin * h)
                            width = int(bbox.width * w)
                            height = int(bbox.height * h)
                            conf = float(detection.score[0]) if detection.score else 0.7
                            
                            # Clamp to frame bounds
                            x = max(0, x)
                            y = max(0, y)
                            width = min(w - x, width)
                            height = min(h - y, height)
                            
                            if width > 0 and height > 0 and conf > CONFIDENCE_THRESHOLD:
                                faces.append((x, y, width, height, conf))
                except Exception as e:
                    logger.debug(f"MediaPipe inference error: {e}, trying cascade...")
            
            if not faces and self.model_type == 'cascade' and self.detector is not None:
                # OpenCV Cascade Classifier (fallback) - optimized parameters
                try:
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    cascade_faces = self.detector.detectMultiScale(
                        gray, 
                        scaleFactor=1.05,
                        minNeighbors=4,
                        minSize=(20, 20),
                        maxSize=(400, 400)
                    )

                    for (x, y, w, h) in cascade_faces:
                        faces.append((x, y, w, h, 0.75))
                except Exception as e:
                    logger.debug(f"Cascade inference error: {e}")
            
            if len(faces) > 0:
                logger.info(f"✓ Detected {len(faces)} face(s) using {self.model_type}")
            
            return faces
                
        except Exception as e:
            logger.error(f"Error detecting faces ({self.model_type}): {e}")
            return []

    def draw_detections(self, frame: np.ndarray, detections: List[Tuple],
                       labels: List[str] = None) -> np.ndarray:
        """Draw bounding boxes and labels on frame"""
        if frame is None:
            return frame
            
        frame_copy = frame.copy()
        
        for idx, (x, y, w, h, conf) in enumerate(detections):
            # Draw bounding box
            cv2.rectangle(frame_copy, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Draw label
            label = f"Face {idx + 1}: {conf:.2f}"
            if labels and idx < len(labels):
                label = f"{labels[idx]}: {conf:.2f}"
            
            cv2.putText(frame_copy, label, (x, y - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return frame_copy

    def extract_face_roi(self, frame: np.ndarray, x: int, y: int, 
                        w: int, h: int) -> np.ndarray:
        """Extract face region of interest"""
        return frame[y:y+h, x:x+w]

    def get_device_info(self) -> dict:
        """Get device information"""
        return {
            'device': 'CPU',
            'cuda_available': False,
            'model_loaded': self.model_type is not None,
            'model_type': self.model_type or 'none'
        }
