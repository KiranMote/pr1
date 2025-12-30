# 🎬 CCTV RTSP AI Attendance System - Getting Started

Welcome! This guide will get you up and running in minutes.

## 📦 What You Have

A complete, production-ready CCTV surveillance and attendance system with:
- ✅ Real-time RTSP video streaming
- ✅ AI face detection & recognition
- ✅ Automatic attendance marking
- ✅ Web-based dashboard
- ✅ Attendance analytics
- ✅ Multi-camera support

## ⏱️ Setup Time: 15-20 minutes (including dependency downloads)

---

## 🚀 Step 1: Quick Setup (2 minutes)

### Windows Users
```bash
# Just double-click this file:
setup.bat

# Or open Command Prompt and run:
setup.bat
```

### Linux/Mac Users
```bash
# Open Terminal and run:
bash setup.sh
```

**What it does:**
- Creates Python virtual environment
- Installs all 50+ dependencies
- Validates installation

**First time?** It may take 10-15 minutes while downloading ML models.

---

## 📱 Step 2: RTSP Camera Setup (3 minutes)

You need an RTSP camera source. Your RTSP Camera App is already configured!

### Start Your Camera
1. Open **RTSP Camera App** on your Android phone
2. Go to **Settings**
3. Confirm these settings:
   ```
   Username: kiran
   Password: 143800
   Port: 1945
   FPS: 30
   ```
4. Tap **Start Server** button

### Get Your Phone's IP
1. Open **WiFi Settings** on your phone
2. Tap connected network → **Details**
3. Note the **IP address** (e.g., `192.168.1.100`)

### Test Connection
```bash
# Windows - Open Command Prompt:
ping 192.168.1.100

# Should show: "Reply from 192.168.1.100"
```

---

## 🌐 Step 3: Start Application (1 minute)

### Windows Users
```bash
# Just double-click:
run.bat

# Or from Command Prompt:
run.bat
```

### Linux/Mac Users
```bash
bash run.sh
```

**Browser automatically opens** to: `http://localhost:8501`

If not, manually open your browser and go to: **http://localhost:8501**

---

## 📹 Step 4: Add Your Camera (2 minutes)

1. **Click "Camera Manager"** in left sidebar
2. **Click "Add Camera"** tab
3. **Fill in:**
   - Camera Name: `My Phone` (or any name)
   - IP Address: `192.168.1.100` (from step 2)
   - Port: `1945`
   - Username: `kiran`
   - Password: `143800`
   - FPS: `30`
4. **Check "Enable Auto-Attendance"** ✓
5. **Click "✅ Add Camera"**

If error "Camera with name already exists":
- Just use a different name like "Phone Camera 2"

---

## 📡 Step 5: Start Streaming (1 minute)

1. **Click "Live Stream"** in left sidebar
2. **Select your camera** from dropdown
3. **Check "Face Detection"** ✓
4. **Check "Auto-Attendance"** ✓
5. **Watch live video from your phone!**

You should see:
- Real-time video feed
- Green boxes around detected faces
- Confidence scores
- Automatic attendance marking

---

## 📊 Step 6: View Results (1 minute)

1. **Point camera at your face** (or anyone's)
2. **Wait 2-3 seconds** for detection
3. **Watch "People Detected" count increase**
4. **Click "Attendance Records"** in sidebar
5. **See your attendance recorded!**

---

## 📚 Where to Go Next

### Understand the Dashboard
- **📊 Dashboard** - See overall statistics
- **📹 Camera Manager** - Add/edit cameras
- **📡 Live Stream** - Watch real-time video
- **📋 Attendance Records** - View/export attendance
- **⚙️ Settings** - Adjust detection sensitivity

### Read Documentation
- **QUICKSTART.md** - More detailed guide
- **SETUP_GUIDE.md** - Complete troubleshooting
- **README.md** - Full feature documentation

### Advanced Features
- Multiple cameras
- Face recognition database
- CSV export
- Real-time analytics
- GPU acceleration (if available)

---

## 🆘 Quick Troubleshooting

### "Camera won't connect"
```
1. Make sure RTSP app is running on phone
2. Check phone and PC are on same WiFi
3. Verify IP address is correct:
   - Run: ping 192.168.1.100
   - Should respond
4. Restart RTSP app
```

### "No video showing"
```
1. Check camera is selected in dropdown
2. Verify camera is connected (green dot)
3. Try closing and reopening Live Stream
4. Restart RTSP Camera app
```

### "Face detection not working"
```
1. Ensure good lighting
2. Move face closer to camera
3. Make sure Face Detection checkbox is checked ✓
4. Restart the app
```

### "Can't run setup.bat"
```
Windows PowerShell users:
1. Right-click setup.bat
2. Select "Run as Administrator"

Or manually:
1. Open Command Prompt as Administrator
2. Navigate to project folder
3. Type: python -m venv venv
4. Type: venv\Scripts\activate
5. Type: pip install -r requirements.txt
```

---

## ✅ Verification Checklist

- [ ] setup.bat/setup.sh completed without errors
- [ ] RTSP Camera app running on phone
- [ ] Phone IP found (ping works)
- [ ] run.bat/run.sh started (browser opened)
- [ ] Camera added in Camera Manager
- [ ] Live stream shows video
- [ ] Face detection working (green boxes visible)
- [ ] Attendance record created

---

## 🎯 What's Happening Behind the Scenes

1. **RTSP Stream** - Phone camera → Computer via WiFi
2. **Face Detection** - YOLOv5 AI finds faces in each frame
3. **Face Recognition** - Compares detected faces to database
4. **Attendance Marking** - Automatically records detected person
5. **Database** - Stores all records in local SQLite database
6. **Dashboard** - Shows real-time stats and analytics

---

## 📱 RTSP Camera App Details

**App Name:** RTSP Camera  
**Developer:** Special Projects  
**Download:** Google Play Store  
**Version:** Latest  

**Your Configuration:**
```
Username: kiran
Password: 143800
Port: 1945
Resolution: 1280×720
FPS: 30
Codec: H.264
```

---

## 💡 Pro Tips

1. **Better lighting = Better detection**
   - Good lighting significantly improves face detection
   - Avoid backlighting (sunlight from behind)

2. **Optimal distance: 1-2 meters**
   - Too close: Face fills entire camera
   - Too far: Face too small to detect
   - Sweet spot: 1-2 meters away

3. **Position camera at eye level**
   - Tilted/angled cameras work but frontal is best
   - Avoid looking down or up

4. **Keep RTSP app running**
   - Don't close the app while streaming
   - Keep phone screen on (or adjust timeout)
   - Ensure WiFi connection stable

5. **For multiple people**
   - Each person's face is detected and recorded separately
   - Cooldown is 5 seconds (can adjust in settings)

---

## 🔒 Security Notes

- **Local only** - All data stored on your computer
- **No cloud** - No data sent to external servers
- **Database backup** - Auto-backup database regularly
- **Credentials** - RTSP credentials stored locally

---

## 🎓 Key Concepts

**RTSP:** Real-time Streaming Protocol  
- Standard video streaming protocol
- Real-time video over WiFi/Internet

**Face Detection:** Locating faces in video
- Uses YOLOv5 AI model
- Very fast (~15ms per frame)

**Face Recognition:** Identifying who the face belongs to
- Uses DeepFace AI model
- Compares face with known database

**Attendance:** Recording who was present and when
- Automatic marking when face detected
- Stores confidence score

---

## 📞 Need More Help?

| Question | Answer |
|----------|--------|
| How do I add another camera? | Camera Manager → Add Camera (repeat) |
| Can I export attendance? | Yes! Attendance Records → Download CSV |
| How long are records kept? | Indefinitely (until manually deleted) |
| Can I access from my phone? | Yes, with ngrok or port forwarding |
| Will it work with IP cameras? | Yes! Any RTSP-compatible camera |
| What if I don't have GPU? | Still works, just slower (CPU mode) |

---

## 🚀 You're Ready!

All systems configured. You can now:
- ✅ Stream video in real-time
- ✅ Detect faces automatically
- ✅ Mark attendance instantly
- ✅ View attendance records
- ✅ Export attendance data

**Happy monitoring! 🎬**

---

## 📖 Document Map

| Document | Purpose |
|----------|---------|
| **THIS FILE** | Quick getting started |
| QUICKSTART.md | 5-minute quick start |
| SETUP_GUIDE.md | Complete setup & troubleshooting |
| README.md | Full feature documentation |
| PROJECT_SUMMARY.md | Technical project details |

---

**Version:** 1.0.0  
**Created:** December 2025  
**Status:** ✅ Ready to Use
