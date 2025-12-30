# CCTV RTSP Integration & AI Attendance System

## 🎯 Project Overview

A comprehensive real-time CCTV RTSP integration system with face recognition and automatic attendance marking. Built with Python, Streamlit, OpenCV, and Deep Learning models.

## ✨ Features

### 1. **RTSP Camera Management**
- Add/Remove multiple RTSP cameras
- Real-time connection status monitoring
- Online/Offline/Streaming status indicators
- Automatic reconnection with configurable retry attempts

### 2. **Live Video Streaming**
- Real-time H.264 video streaming from RTSP sources
- 30+ FPS smooth streaming capability
- Frame-by-frame processing for face detection
- Status badge and timestamp overlay

### 3. **Face Detection & Recognition**
- YOLOv5 based face detection
- DeepFace powered face recognition
- Real-time bounding box visualization
- Confidence score display for each detection

### 4. **Automatic Attendance**
- Auto-marking with configurable cooldown period
- Face confidence threshold verification
- Multiple face detection support
- Timestamp and confidence recording

### 5. **Attendance Dashboard**
- Real-time attendance statistics
- Daily and per-camera attendance charts
- Attendance record filtering and export
- Unique person tracking

### 6. **Database**
- SQLite database for persistent storage
- Camera configuration management
- Attendance record keeping
- Known face encoding storage

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Video Processing:** OpenCV, H.264 RTSP
- **Face Detection:** YOLOv5
- **Face Recognition:** DeepFace / OpenCV
- **Deep Learning:** PyTorch
- **Database:** SQLite3
- **Data Processing:** Pandas, NumPy
- **Visualization:** Plotly

## 📋 Prerequisites

- Python 3.8 or higher
- RTSP Camera (or RTSP Camera App on Android phone)
- 4GB+ RAM (8GB+ recommended for GPU)
- NVIDIA GPU (optional, for faster processing)

## 🚀 Installation

### 1. Clone/Setup Project
```bash
cd "c:\Users\kdadasah\OneDrive - Capgemini\Desktop\Project1"
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure RTSP Camera

For your mobile phone with RTSP Camera App:
- **Username:** kiran
- **Password:** 143800
- **Port:** 1945
- **FPS:** 30
- **Stream:** /h264

The RTSP URL format: `rtsp://kiran:143800@<phone_ip>:1945/h264`

Find your phone's IP:
- Connect to same WiFi network
- Go to WiFi settings and note your phone's IP (e.g., 192.168.1.100)

### 5. Run Application
```bash
streamlit run app.py
```

The application will open at `http://localhost:8501`

## 📱 Mobile RTSP Camera Setup

1. **Install RTSP Camera App** from Google Play Store
2. **Open the app and configure:**
   - Username: `kiran`
   - Password: `143800`
   - Port: `1945`
3. **Start the RTSP server** within the app
4. **Note your phone's IP address** (Settings → WiFi → View network)
5. **Use this URL in the application:** `rtsp://kiran:143800@192.168.X.X:1945/h264`

## 🎮 Usage Guide

### Dashboard
- Overview of all cameras and attendance statistics
- Real-time status indicators
- Daily attendance trends
- Recent attendance records

### Camera Manager
1. **Add Camera:**
   - Enter camera name
   - IP address of RTSP source
   - Username and password
   - Port number
   - Toggle auto-attendance option

2. **Connect/Disconnect:**
   - View all configured cameras
   - Connect/disconnect cameras
   - Edit camera settings

### Live Stream
1. Select camera from dropdown
2. Enable face detection and auto-attendance as needed
3. Watch real-time stream with:
   - Face detections with confidence scores
   - Real-time person identification
   - Automatic attendance marking
4. View session statistics in real-time

### Attendance Records
- Filter by camera, date range, person
- View attendance summary
- Export attendance as CSV
- Analyze attendance statistics per person and camera

### Settings
- Configure RTSP connection parameters
- Adjust face detection sensitivity
- Manage known faces
- View system information
- Database statistics

## 🔧 Configuration

Edit `config/settings.py` to customize:

```python
# RTSP Connection
RTSP_CONNECTION_TIMEOUT = 10  # seconds
RTSP_RECONNECT_INTERVAL = 5   # seconds
MAX_RECONNECT_ATTEMPTS = 3

# Video Streaming
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30
JPEG_QUALITY = 80

# Face Detection
CONFIDENCE_THRESHOLD = 0.5
FACE_DETECTION_MODEL = "yolov5s"  # yolov5s, yolov5m, yolov5l, yolov5x

# Attendance
ATTENDANCE_COOLDOWN = 5  # seconds between marking same person
CONFIDENCE_MIN_THRESHOLD = 0.4
```

## 📊 Database Schema

### Cameras Table
- id: Camera ID
- name: Camera name
- rtsp_url: Full RTSP URL
- username: RTSP username
- password: RTSP password
- port: RTSP port
- fps: Frames per second
- is_active: Active status
- auto_attendance: Auto-marking enabled
- created_at: Creation timestamp
- updated_at: Last update timestamp

### Attendance Table
- id: Record ID
- camera_id: Associated camera
- person_name: Detected person
- timestamp: Detection time
- confidence_score: Detection confidence
- face_encoding: Encoded face data

### Camera Status Table
- id: Status ID
- camera_id: Associated camera
- status: online/offline/streaming
- last_frame_time: Last frame timestamp
- frame_count: Processed frames
- error_message: Error details
- updated_at: Status update time

### Known Faces Table
- id: Face ID
- person_name: Person identifier
- face_encoding: Encoded face data
- created_at: Creation timestamp

## 🎯 Key Features in Detail

### Real-Time Face Detection
- Processes each frame from RTSP stream
- Uses YOLOv5 for fast and accurate detection
- Handles multiple faces simultaneously
- Provides confidence scores

### Face Recognition
- Compares detected faces against known encodings
- Uses DeepFace (Facenet512) for deep learning embeddings
- Falls back to histogram-based matching
- Distance-based similarity computation

### Attendance Marking
- Automatic marking when confidence > threshold
- Cooldown period to avoid duplicate marks
- Timestamp precision to the second
- Confidence score recording

### Multi-Camera Support
- Unlimited camera connections
- Independent status tracking
- Per-camera auto-attendance control
- Simultaneous streaming capability

## 📈 Performance Considerations

### For Better Performance:
1. Use NVIDIA GPU (if available) - significantly faster face detection
2. Reduce frame resolution if CPU limited
3. Increase RTSP connection timeout for slow networks
4. Use yolov5s model for speed, yolov5x for accuracy
5. Adjust confidence thresholds to filter false positives

### System Requirements:
- **Minimum:** Intel i5, 8GB RAM, 1Mbps internet
- **Recommended:** Intel i7+, 16GB RAM, 5Mbps internet, NVIDIA GPU

## 🐛 Troubleshooting

### Camera Won't Connect
- Verify phone and computer are on same network
- Check firewall settings
- Confirm RTSP app is running on phone
- Test IP connectivity: `ping <phone_ip>`

### Low Frame Rate
- Reduce FRAME_WIDTH and FRAME_HEIGHT
- Disable face detection temporarily
- Check network bandwidth
- Move closer to WiFi router

### Face Detection Errors
- Ensure good lighting
- Increase CONFIDENCE_THRESHOLD
- Check camera angle (face should be clearly visible)
- Verify CUDA/GPU availability

### High CPU Usage
- Reduce FPS setting
- Disable auto-attendance
- Use smaller face detection model (yolov5s)
- Process fewer frames per second

## 📝 License

This project is created for educational and commercial use.

## 🤝 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review settings in `config/settings.py`
3. Check console logs for error messages

## 📚 Additional Resources

- [RTSP Specification](https://en.wikipedia.org/wiki/Real_Time_Streaming_Protocol)
- [YOLOv5 Documentation](https://github.com/ultralytics/yolov5)
- [DeepFace GitHub](https://github.com/serengp/deepface)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenCV Documentation](https://docs.opencv.org/)

---

**Version:** 1.0.0  
**Last Updated:** December 2025
