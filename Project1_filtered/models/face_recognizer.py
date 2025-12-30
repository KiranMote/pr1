import numpy as np
import cv2
from typing import Tuple, Optional, List
import pickle
import os
from scipy.spatial.distance import euclidean
from config.settings import *
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    logger.warning("DeepFace not available, using basic face encoding")


class FaceRecognizer:
    def __init__(self):
        """Initialize face recognizer"""
        self.known_face_encodings = {}
        self.deepface_available = DEEPFACE_AVAILABLE
        if DEEPFACE_AVAILABLE:
            logger.info("Using DeepFace for face recognition")
        else:
            logger.info("Using OpenCV for face encoding")

    def get_face_encoding(self, face_roi: np.ndarray) -> Optional[np.ndarray]:
        """
        Get face encoding/embedding
        Returns numpy array of face encoding
        """
        if face_roi is None or face_roi.size == 0:
            return None

        try:
            if self.deepface_available:
                try:
                    # Use DeepFace to get embeddings
                    embedding = DeepFace.represent(face_roi, model_name="Facenet512",
                                                  enforce_detection=False)
                    if embedding and len(embedding) > 0:
                        return np.array(embedding[0]["embedding"])
                except Exception as e:
                    logger.debug(f"DeepFace error: {e}, falling back to basic encoding")
            
            # Fallback: Use simple histogram-based encoding (grayscale resized)
            gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
            encoding = cv2.resize(gray, (128, 128)).flatten().astype(np.float32)
            # L2 normalize encoding for cosine similarity
            norm = np.linalg.norm(encoding)
            if norm > 0:
                encoding = encoding / norm
            return encoding

        except Exception as e:
            logger.error(f"Error getting face encoding: {e}")
            return None

    def compare_faces(self, encoding1: np.ndarray, encoding2: np.ndarray,
                     threshold: float = FACE_DISTANCE_THRESHOLD) -> Tuple[bool, float]:
        """
        Compare two face encodings using cosine similarity.
        Returns (is_match, similarity) where similarity is in [0,1].
        """
        if encoding1 is None or encoding2 is None:
            return False, 0.0

        try:
            # Ensure both embeddings are 1D numpy arrays
            a = np.asarray(encoding1, dtype=np.float32).flatten()
            b = np.asarray(encoding2, dtype=np.float32).flatten()
            if a.size == 0 or b.size == 0:
                return False, 0.0

            # If sizes differ, resample the larger to the smaller length (linear interpolation)
            if a.size != b.size:
                try:
                    target_len = min(a.size, b.size)
                    xa = np.linspace(0.0, 1.0, a.size)
                    xb = np.linspace(0.0, 1.0, b.size)
                    xnew = np.linspace(0.0, 1.0, target_len)
                    a = np.interp(xnew, xa, a).astype(np.float32)
                    b = np.interp(xnew, xb, b).astype(np.float32)
                    logger.debug(f"Resampled encodings to common length {target_len}")
                except Exception as e:
                    logger.warning(f"Failed to resample encodings: {e}")
                    return False, 0.0

            # L2-normalize (safe if already normalized)
            na = np.linalg.norm(a)
            nb = np.linalg.norm(b)
            if na == 0 or nb == 0:
                return False, 0.0
            a = a / na
            b = b / nb

            # Cosine similarity
            similarity = float(np.dot(a, b))
            is_match = similarity >= threshold
            return is_match, similarity
        except Exception as e:
            logger.error(f"Error comparing faces: {e}")
            return False, 0.0

    def recognize_face(self, face_roi: np.ndarray, known_faces: dict,
                      threshold: float = FACE_DISTANCE_THRESHOLD) -> Tuple[Optional[str], float]:
        """
        Recognize face against known faces
        Returns (person_name, confidence)
        """
        if not known_faces:
            return None, 0.0

        encoding = self.get_face_encoding(face_roi)
        if encoding is None:
            return None, 0.0

        best_match = None
        best_similarity = 0.0

        for person_name, known_encoding in known_faces.items():
            is_match, similarity = self.compare_faces(encoding, known_encoding, threshold)
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = person_name if is_match else None

        # Confidence is the best similarity (0..1)
        confidence = float(best_similarity) if best_similarity > 0 else 0.0
        return best_match, confidence

    def add_known_face(self, person_name: str, face_roi: np.ndarray) -> bool:
        """Add face encoding to known faces"""
        encoding = self.get_face_encoding(face_roi)
        if encoding is not None:
            self.known_face_encodings[person_name] = encoding
            return True
        return False

    def load_known_faces_from_db(self, db_handler) -> int:
        """Load known face encodings from database"""
        count = 0
        try:
            known_faces = db_handler.get_known_faces()
            for face in known_faces:
                if face.get('face_encoding'):
                    encoding = np.frombuffer(face['face_encoding'], dtype=np.float32)
                    if encoding.size > 0:
                        # Normalize encoding for cosine similarity
                        norm = np.linalg.norm(encoding)
                        if norm > 0:
                            encoding = encoding / norm
                        self.known_face_encodings[face['person_name']] = encoding
                    count += 1
            logger.info(f"Loaded {count} known faces from database")
        except Exception as e:
            logger.error(f"Error loading known faces: {e}")
        return count

    def get_known_faces(self) -> dict:
        """Get all known face encodings"""
        return self.known_face_encodings

    def clear_known_faces(self):
        """Clear all known faces"""
        self.known_face_encodings.clear()
