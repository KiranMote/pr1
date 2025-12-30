# 📘 Complete Setup & Deployment Guide

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation Steps](#installation-steps)
3. [RTSP Camera Setup](#rtsp-camera-setup)
4. [Application First Run](#application-first-run)
5. [Troubleshooting](#troubleshooting)
6. [Advanced Configuration](#advanced-configuration)
7. [Performance Optimization](#performance-optimization)

---

## System Requirements

### Minimum Requirements
- **OS:** Windows 10/11, Linux, macOS
- **Python:** 3.8 or higher
- **RAM:** 4GB
- **Storage:** 2GB free space
- **Internet:** 1Mbps (for RTSP streaming)

### Recommended Requirements
- **OS:** Windows 10/11 (Latest)
- **Python:** 3.10+
- **RAM:** 8GB+
- **GPU:** NVIDIA GPU with CUDA support (significantly faster)
- **Storage:** 5GB+ free space
- **Internet:** 5Mbps+ (for stable 30fps)

### Check Your System
```bash
# Check Python version
python --version  # Should be 3.8+

# Check available RAM
# Windows: Task Manager > Performance > Memory
# Linux: free -h
# Mac: About This Mac > Memory

# Check GPU (if you have NVIDIA)
nvidia-smi  # Should show GPU info if CUDA installed
```

---

## Installation Steps

### Step 1: Clone/Download Project

Project is located at: `C:\Users\kdadasah\OneDrive - Capgemini\Desktop\Project1`

If setting up elsewhere:
```bash
cd C:\path\to\your\project\directory
```

### Step 2: Run Setup (Automatic)

#### Windows (Recommended)
```bash
# Double-click setup.bat
# OR from Command Prompt/PowerShell:
setup.bat
```

#### Linux/Mac
```bash
bash setup.sh
```

**What setup.sh/bat does:**
- Creates Python virtual environment
- Installs all required dependencies
- Validates installation

**First-time duration:** 10-20 minutes (depends on internet speed)

### Step 3: Verify Installation

After setup completes:
```bash
# Activate virtual environment manually
venv\Scripts\activate  # Windows
# OR
source venv/bin/activate  # Linux/Mac

# Check installed packages
pip list | grep -E "streamlit|opencv|torch"
```

Expected output should show:
- streamlit >= 1.28.1
- opencv-python >= 4.8.1.78
- torch >= 2.0.1
- yolov5 >= 7.0.13

---

## RTSP Camera Setup

### Prerequisites
- Smartphone with Android (iOS coming soon)
- WiFi network for both phone and computer
- RTSP Camera App installed

### Step 1: Install RTSP Camera App

1. Open Google Play Store on your phone
2. Search for "RTSP Camera"
3. Install "[RTSP Camera App by Special Projects](https://play.google.com/store/apps/details?id=com.specialprojects.streamrtsp)"
4. Grant all requested permissions

### Step 2: Configure RTSP Camera App

1. Open the RTSP Camera App
2. Tap **Settings** (gear icon)
3. Configure:
   ```
   Username: kiran
   Password: 143800
   Port: 1945
   Resolution: 1280×720 (or 640×480 for better performance)
   FPS: 30
   Video codec: H.264
   Audio: Disable (optional)
   ```
4. Tap **Start Server** button
5. You should see "Server running at..." message

### Step 3: Get Your Phone's IP Address

#### Method 1: From RTSP App (Easiest)
- Open RTSP Camera app
- Look for "Server running at: rtsp://..."
- Note the IP address (e.g., `192.168.1.100`)

#### Method 2: From WiFi Settings
- Go to **Settings** → **WiFi**
- Tap on your connected network
- Look for "IP address" field

#### Method 3: From Command Line
```bash
# Windows - Command Prompt
ipconfig

# Linux/Mac - Terminal
ifconfig

# Look for IPv4 address under your WiFi/Ethernet adapter
```

**Example IP:** `192.168.1.100`

### Step 4: Test Connection

Verify your phone is reachable:
```bash
# Windows
ping 192.168.1.100

# Linux/Mac
ping -c 4 192.168.1.100
```

Expected output:
```
Pinging 192.168.1.100 with 32 bytes of data:
Reply from 192.168.1.100: bytes=32 time=25ms TTL=64
```

### Step 5: Test RTSP Stream (Optional)

```bash
# Using ffprobe (if installed)
ffprobe rtsp://kiran:143800@192.168.1.100:1945/h264

# Using VLC Media Player
# File → Open Network Stream
# rtsp://kiran:143800@192.168.1.100:1945/h264
```

---

## Application First Run

### Starting the Application

#### Windows (Easiest)
```bash
# Double-click run.bat
# OR from Command Prompt/PowerShell:
run.bat
```

#### Linux/Mac
```bash
bash run.sh
```

#### Manual Start
```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run application
streamlit run app.py
```

### Browser Access

Application automatically opens at: `http://localhost:8501`

If not, manually open: `http://127.0.0.1:8501`

### Initial Setup Wizard

#### Step 1: Dashboard (First Page)
- Shows system metrics
- No cameras yet, that's normal

#### Step 2: Camera Manager
1. Click **Camera Manager** in sidebar
2. Click **Add Camera** tab
3. Fill in:
   - **Camera Name:** "My Phone Camera" (or any name)
   - **IP Address:** `192.168.1.100` (your phone's IP)
   - **Port:** `1945`
   - **Username:** `kiran`
   - **Password:** `143800`
   - **FPS:** `30`
   - **Enable Auto-Attendance:** ✓ (optional)
4. Click **✅ Add Camera**

#### Step 3: Test Live Stream
1. Click **Live Stream** in sidebar
2. Select your camera
3. Enable **Face Detection** ✓
4. You should see live video from your phone!

#### Step 4: Mark Attendance
1. Enable **Auto-Attendance** ✓
2. Point camera at your face
3. Watch as your face is detected
4. Attendance is marked automatically

#### Step 5: View Records
1. Click **Attendance Records** in sidebar
2. See all marked attendance
3. Filter by date, camera, or person

---

## Troubleshooting

### Connection Issues

#### "Camera won't connect"
```
Possible causes:
1. Phone and computer on different networks
2. Firewall blocking port 1945
3. RTSP app not running on phone
4. Wrong IP address

Solutions:
- Verify both devices on same WiFi: Settings → WiFi → Connected network
- Ping phone: ping 192.168.1.100
- Restart RTSP app on phone
- Check correct IP in phone WiFi settings
- Try connecting from different USB port (if using USB tether)
```

#### "Connection timeout"
```
Possible causes:
1. Slow network
2. Too far from WiFi router
3. RTSP connection timeout too short

Solutions:
- Move closer to WiFi router
- Reduce number of connected devices
- Increase RTSP_CONNECTION_TIMEOUT in config/settings.py
- Use 5GHz WiFi if available
```

#### "No video feed after connecting"
```
Possible causes:
1. Camera stream URL incorrect
2. Invalid credentials
3. Port already in use

Solutions:
- Verify RTSP URL: rtsp://kiran:143800@<ip>:1945/h264
- Check credentials in RTSP app settings
- Change port number if 1945 in use
- Restart RTSP app
- Restart computer
```

### Performance Issues

#### "High CPU usage (80%+)"
```
Solutions:
1. Disable face detection: Live Stream → Uncheck "Face Detection"
2. Reduce frame size: config/settings.py → FRAME_WIDTH = 480
3. Reduce FPS: Camera Manager → Edit Camera → Lower FPS
4. Use lighter model: config/settings.py → FACE_DETECTION_MODEL = "yolov5s"
5. Close other applications
6. Restart Streamlit app
```

#### "Low frame rate (< 20fps)"
```
Solutions:
1. Check CPU usage (Task Manager)
2. Reduce JPEG_QUALITY in config/settings.py
3. Disable face detection if not needed
4. Use GPU if available (install CUDA)
5. Restart phone camera app
```

#### "Face detection not working"
```
Possible causes:
1. Poor lighting
2. Face too small/far from camera
3. Confidence threshold too high

Solutions:
- Ensure good lighting (face fully visible)
- Move face closer to camera
- Lower CONFIDENCE_THRESHOLD in config/settings.py
- Check console for errors: streamlit run app.py 2>&1 | tee log.txt
```

### Database Issues

#### "Error: database is locked"
```
Solution:
- Close all instances of the application
- Delete database/attendance.db
- Restart application (database will be recreated)
```

#### "Missing attendance records"
```
Solution:
- Check if auto-attendance is enabled for that camera
- Verify confidence threshold isn't too high
- Check Settings → Attendance for cooldown settings
```

### Other Issues

#### "ImportError: No module named..."
```
Solution:
1. Check virtual environment is activated:
   Windows: (venv) should show in terminal
2. Reinstall packages:
   pip install -r requirements.txt --force-reinstall
```

#### "Streamlit won't start"
```
Solution:
1. Verify Python installation: python --version
2. Activate venv: venv\Scripts\activate
3. Try: streamlit run app.py --logger.level=debug
4. Check for port conflict: netstat -an | findstr 8501 (Windows)
```

---

## Advanced Configuration

### Tuning Detection Accuracy

Edit `config/settings.py`:

```python
# More detections (more false positives)
CONFIDENCE_THRESHOLD = 0.3  # Default: 0.5

# Require higher confidence for marking
CONFIDENCE_MIN_THRESHOLD = 0.7  # Default: 0.4

# Stricter face matching
FACE_DISTANCE_THRESHOLD = 0.4  # Default: 0.6

# Faster repeated detections
ATTENDANCE_COOLDOWN = 3  # Default: 5 (seconds)
```

### Using GPU (NVIDIA CUDA)

1. **Install NVIDIA CUDA:**
   - Download from https://developer.nvidia.com/cuda-downloads
   - Follow installation instructions
   - Verify: `nvidia-smi` in terminal

2. **Update PyTorch:**
   ```bash
   pip uninstall torch torchvision
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Verify GPU usage:**
   - Open `nvidia-smi` in another terminal
   - Watch GPU usage spike when face detection runs

**Result:** 2-5x faster processing

### Multiple Cameras Setup

1. Start server normally:
   ```bash
   streamlit run app.py
   ```

2. In browser, open multiple tabs:
   - Tab 1: `localhost:8501?camera=1`
   - Tab 2: `localhost:8501?camera=2`
   - etc.

Or open different ports in different sessions:
```bash
# Terminal 1
streamlit run app.py --server.port 8501

# Terminal 2  
streamlit run app.py --server.port 8502
```

### Database Backup

```bash
# Backup database
copy database\attendance.db database\attendance_backup.db

# Or for scheduled backups, create backup.bat:
@echo off
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c%%a%%b)
copy database\attendance.db database\backups\attendance_%mydate%.db
```

### Remote Access Setup

To access from different network (e.g., from office):

1. **Using ngrok (easiest):**
   ```bash
   # Install: https://ngrok.com/download
   ngrok http 8501
   # Share the public URL
   ```

2. **Using port forwarding:**
   - Configure router port forwarding
   - Forward port 8501 to computer's IP
   - Share `http://your-public-ip:8501`

**Security Warning:** Use authentication for remote access!

---

## Performance Optimization

### For Low-End Computers (2GB RAM)

```python
# config/settings.py
FRAME_WIDTH = 320
FRAME_HEIGHT = 240
FPS = 15
FACE_DETECTION_MODEL = "yolov5s"
CONFIDENCE_THRESHOLD = 0.6
ATTENDANCE_COOLDOWN = 10
```

### For High-End Computers (16GB+ RAM + GPU)

```python
# config/settings.py
FRAME_WIDTH = 1280
FRAME_HEIGHT = 960
FPS = 30
FACE_DETECTION_MODEL = "yolov5x"
CONFIDENCE_THRESHOLD = 0.4
JPEG_QUALITY = 90
```

### Network Optimization

```python
# config/settings.py
# For slow networks (< 5Mbps)
FRAME_WIDTH = 480
FRAME_HEIGHT = 360
JPEG_QUALITY = 60
FPS = 15

# For fast networks (> 10Mbps)
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
JPEG_QUALITY = 85
FPS = 30
```

---

## Next Steps

1. ✅ Complete setup
2. ✅ Configure RTSP camera
3. ✅ Add camera in application
4. ✅ Test live stream
5. 📋 Create backup of database regularly
6. 🎓 Learn advanced features (face recognition, etc.)
7. 📊 Export and analyze attendance data

---

## Support & Resources

- **Documentation:** README.md
- **Quick Start:** QUICKSTART.md
- **Issues:** Check console output for error messages
- **Logs:** Located in application directory

---

## Frequently Asked Questions

**Q: Can I use multiple cameras?**
A: Yes! Add as many RTSP cameras as your network can handle.

**Q: Will it work with IP cameras?**
A: Yes! Any RTSP-compatible camera works (TP-Link, Hikvision, etc.)

**Q: Can I access from phone?**
A: Yes! Use ngrok or port forwarding to access remotely.

**Q: How long are records kept?**
A: Indefinitely, until manually deleted from database.

**Q: Can I recognize specific people?**
A: Yes! Feature available in Settings → Face Recognition.

---

**Version:** 1.0.0  
**Last Updated:** December 2025
