import cv2
import numpy as np
from typing import Optional, Tuple, List
import time
import threading
from urllib.parse import quote
from config.settings import *


class RTSPCamera:
    def __init__(self, camera_id: int, name: str, rtsp_url: str, 
                 username: str = "", password: str = "", port: int = 1945):
        self.camera_id = camera_id
        self.name = name
        self.username = username
        self.password = password
        self.port = port
        
        # Build RTSP URL if not provided completely
        if not rtsp_url.startswith('rtsp://'):
            if username and password:
                self.rtsp_url = f"rtsp://{quote(username)}:{quote(password)}@{rtsp_url}:{port}/h264"
            else:
                self.rtsp_url = f"rtsp://{rtsp_url}:{port}/h264"
        else:
            self.rtsp_url = rtsp_url
        
        self.cap = None
        self.is_connected = False
        self.current_frame = None
        self.frame_count = 0
        self.last_frame_time = None
        self.fps = 30
        self.width = FRAME_WIDTH
        self.height = FRAME_HEIGHT
        self.lock = threading.Lock()

    def connect(self) -> bool:
        """Establish RTSP connection"""
        try:
            self.cap = cv2.VideoCapture(self.rtsp_url)
            
            # Set camera properties for faster streaming and longer timeout
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            # Increase timeout to match RTSP_CONNECTION_TIMEOUT setting
            self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, RTSP_CONNECTION_TIMEOUT * 1000)
            
            # Try to read first frame
            ret, frame = self.cap.read()
            if ret:
                self.is_connected = True
                self.current_frame = frame
                self.frame_count = 1
                self.last_frame_time = time.time()
                print(f"[{self.name}] Connected successfully")
                return True
            else:
                self.is_connected = False
                if self.cap:
                    self.cap.release()
                print(f"[{self.name}] Failed to read frame")
                return False
                
        except Exception as e:
            self.is_connected = False
            print(f"[{self.name}] Connection error: {str(e)}")
            return False

    def disconnect(self):
        """Close RTSP connection"""
        if self.cap:
            self.cap.release()
        self.is_connected = False
        print(f"[{self.name}] Disconnected")

    def get_frame(self) -> Optional[np.ndarray]:
        """Get current frame"""
        try:
            if self.is_connected and self.cap:
                ret, frame = self.cap.read()
                if ret:
                    with self.lock:
                        self.current_frame = frame
                        self.frame_count += 1
                        self.last_frame_time = time.time()
                    return frame
                else:
                    self.is_connected = False
                    return None
            return None
        except Exception as e:
            print(f"[{self.name}] Frame read error: {str(e)}")
            self.is_connected = False
            return None

    def get_current_frame(self) -> Optional[np.ndarray]:
        """Get last captured frame without reading new one"""
        with self.lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
        return None

    def resize_frame(self, frame: np.ndarray, width: int = 640, 
                    height: int = 480) -> np.ndarray:
        """Resize frame maintaining aspect ratio"""
        return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)

    def get_status(self) -> dict:
        """Get camera status"""
        return {
            'id': self.camera_id,
            'name': self.name,
            'is_connected': self.is_connected,
            'frame_count': self.frame_count,
            'last_frame_time': self.last_frame_time,
            'rtsp_url': self.rtsp_url
        }


class RTSPStreamManager:
    def __init__(self):
        self.cameras = {}
        self.lock = threading.Lock()

    def add_camera(self, camera_id: int, name: str, rtsp_url: str,
                  username: str = "", password: str = "", port: int = 1945) -> RTSPCamera:
        """Add and initialize camera"""
        with self.lock:
            if camera_id in self.cameras:
                self.cameras[camera_id].disconnect()
            
            camera = RTSPCamera(camera_id, name, rtsp_url, username, password, port)
            self.cameras[camera_id] = camera
            return camera

    def get_camera(self, camera_id: int) -> Optional[RTSPCamera]:
        """Get camera object"""
        return self.cameras.get(camera_id)

    def connect_camera(self, camera_id: int) -> bool:
        """Connect to camera"""
        camera = self.get_camera(camera_id)
        if camera:
            return camera.connect()
        return False

    def disconnect_camera(self, camera_id: int):
        """Disconnect from camera"""
        camera = self.get_camera(camera_id)
        if camera:
            camera.disconnect()

    def remove_camera(self, camera_id: int):
        """Remove camera"""
        with self.lock:
            camera = self.cameras.get(camera_id)
            if camera:
                camera.disconnect()
                del self.cameras[camera_id]

    def get_all_cameras(self) -> List[RTSPCamera]:
        """Get all camera objects"""
        return list(self.cameras.values())

    def get_all_statuses(self) -> List[dict]:
        """Get all camera statuses"""
        return [camera.get_status() for camera in self.cameras.values()]
