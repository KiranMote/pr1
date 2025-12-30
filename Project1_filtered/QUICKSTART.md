# CCTV RTSP Integration - Quick Start Guide

## ⚡ 5-Minute Quick Start

### Step 1: Install Dependencies
```bash
cd "c:\Users\kdadasah\OneDrive - Capgemini\Desktop\Project1"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**First time? This may take 5-10 minutes to download models.**

### Step 2: Configure Your RTSP Camera

#### Using Mobile Phone:
1. Install "RTSP Camera App" from Google Play Store
2. Open app → Settings:
   - Username: `kiran`
   - Password: `143800`
   - Port: `1945`
3. Tap "Start server" button
4. Note your phone IP from app or WiFi settings (e.g., `192.168.1.100`)

#### Test Connection:
```bash
# Open Command Prompt and ping your phone
ping 192.168.1.100
```

### Step 3: Run the Application
```bash
streamlit run app.py
```

Browser opens automatically at `http://localhost:8501`

### Step 4: Add Your Camera

1. Go to **Camera Manager** tab
2. Click **Add Camera**
3. Fill in:
   - Camera Name: "Phone Camera" (or any name)
   - IP Address: `192.168.1.100` (your phone IP)
   - Port: `1945`
   - Username: `kiran`
   - Password: `143800`
   - FPS: `30`
4. Click **✅ Add Camera**

### Step 5: Start Live Stream

1. Go to **Live Stream** tab
2. Select your camera
3. Enable **Face Detection** ✓
4. Enable **Auto-Attendance** ✓
5. Watch real-time video with face detection!

### Step 6: Check Attendance

1. Go to **Attendance Records** tab
2. View all detected faces and attendance marks
3. Export as CSV if needed

---

## 🎯 Key RTSP URL Format

```
rtsp://USERNAME:PASSWORD@IP_ADDRESS:PORT/STREAM_PATH
```

**Example:**
```
rtsp://kiran:143800@192.168.1.100:1945/h264
```

---

## 🔍 Finding Your Phone's IP

### Method 1 (Easiest - In RTSP App):
- Open RTSP Camera app
- Look for "Server Status" section
- IP address shown there

### Method 2 (WiFi Settings):
- WiFi Settings → Your Network → Properties
- Look for "IPv4 address"

### Method 3 (Command Line):
```bash
ipconfig
```
Look for IPv4 address under WiFi adapter

---

## ✅ Verification Checklist

- [ ] RTSP Camera App installed on phone
- [ ] Camera app is running (showing "Server running")
- [ ] Phone and PC on same WiFi
- [ ] Phone IP is accessible (ping works)
- [ ] Streamlit app is running
- [ ] Camera added to database
- [ ] Live stream shows video feed
- [ ] Face detection is working

---

## 🚨 Common Issues & Quick Fixes

| Issue | Solution |
|-------|----------|
| Camera won't connect | Verify phone IP, check WiFi network |
| No video feed | Restart RTSP app, check firewall |
| Face detection slow | Reduce frame width/height in settings |
| "Connection timeout" | Increase RTSP_CONNECTION_TIMEOUT in config |
| High CPU usage | Disable face detection, reduce FPS |

---

## 📱 RTSP Camera App Default Settings

These come pre-configured in the app:
```
Username: kiran
Password: 143800
Port: 1945
Resolution: 1280×720
FPS: 30
Codec: H.264
Stream: /h264
```

---

## 🎬 Next Steps

After quick start, explore:
1. **Dashboard** - View statistics and trends
2. **Settings** - Fine-tune detection sensitivity
3. **Attendance Records** - Analyze attendance data
4. **Multiple Cameras** - Add more RTSP sources

---

**Need Help?** Check README.md for detailed documentation.
