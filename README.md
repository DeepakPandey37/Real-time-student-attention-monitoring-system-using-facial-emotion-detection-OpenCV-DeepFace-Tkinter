# 🎓 Student Attention Monitor — Online Class System
## | Real-time Facial Emotion Detection

---

## 📌 Project Overview

A real-time **Student Attention Monitoring System** for online classes that uses
facial emotion detection to track whether a student is attentive or distracted
during a live session.

Built using **OpenCV**, **DeepFace**, **Tkinter**, and **Matplotlib**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎥 Live Webcam Feed | Real-time video embedded inside the desktop GUI |
| 😄 Emotion Detection | Detects 7 emotions: Happy, Sad, Angry, Fear, Disgust, Surprise, Neutral |
| ✅ Attention Scoring | Calculates a live attention % score per session |
| 📊 Live Emotion Chart | Real-time bar chart showing emotion distribution |
| 🔔 Distraction Alert | Alert fires when student is distracted for 6+ consecutive frames |
| ⏱ Session Timer | Tracks total session duration |
| 📋 Stats Dashboard | Total detections, attentive/distracted/no-face frame counts |
| 💾 Auto CSV Logging | Every session is auto-saved to `session_logs.csv` |
| 📄 Session Summary | Popup report after stopping session with verdict |

---

## 🛠 Installation & Setup

### Step 1 — Install Python 3.8+
Download from https://python.org (check "Add to PATH" during install)

### Step 2 — Install required libraries
Open terminal/command prompt in this project folder and run:

```
pip install -r requirements.txt
```

### Step 3 — Run the application

```
python main.py
```

> ⚠️ First run will auto-download DeepFace models (~150 MB). Keep internet on.

---

## 📂 Project Structure

```
StudentAttentionMonitor/
│
├── main.py                  ← Entry point — run this to start the app
├── config.py                ← All colors, constants & app settings
├── emotion_detector.py      ← Webcam capture + DeepFace analysis (background thread)
├── ui_components.py         ← All Tkinter widgets, chart & camera display helpers
├── session_manager.py       ← Session lifecycle (start/stop/reset) + CSV logging
│
├── requirements.txt         ← All dependencies
├── README.md                ← This file
└── session_logs.csv         ← Auto-created after first session
```

---

## 🗂 Module Descriptions

### `main.py` — Application Controller
The central file that wires all modules together.
- Creates the `StudentAttentionMonitor` class
- Initialises `EmotionDetector`, `SessionManager`, and all UI panels
- Runs the real-time UI update loop (`_update_ui`) on the main thread
- Manages the shared `app_state` dictionary read by all modules

### `config.py` — Constants & Settings
Single source of truth for the entire project.
- Colour palette (`BG`, `PANEL`, `GREEN`, `RED`, etc.)
- Emotion-to-colour and emotion-to-emoji mappings
- Attentive / inattentive emotion sets
- App settings: window size, refresh rate, alert threshold, CSV log path

### `emotion_detector.py` — Detection Engine
Handles all computer-vision work on a background daemon thread.
- Opens and releases the webcam via `open_camera()` / `release_camera()`
- `capture_loop()` reads frames, runs Haar Cascade face detection, and calls DeepFace
- Writes results directly into the shared `app_state` dict (thread-safe via lock)

### `ui_components.py` — UI Building Blocks
All Tkinter widget construction and display helpers.
- `build_header()` — top title bar with live clock
- `build_camera_panel()` — left column (webcam view, student name entry, control buttons)
- `build_dashboard_panel()` — right column (emotion card, score bar, stats row, live chart)
- `update_chart()`, `reset_chart()` — live Matplotlib bar chart helpers
- `update_cam_frame()`, `show_cam_placeholder()` — camera display helpers

### `session_manager.py` — Session Lifecycle
Manages session timing, summary popup, and CSV persistence.
- `begin()` — records session start time
- `end()` — shows summary popup with verdict and saves to CSV
- `fresh_state()` — returns a blank `app_state` dict for reset
- `elapsed_hms()` — returns session duration as `(hours, minutes, seconds)`

---

## 🔗 Module Dependency Map

```
main.py
  ├── config.py           (colors, constants)
  ├── EmotionDetector     (emotion_detector.py)
  ├── SessionManager      (session_manager.py)
  └── ui_components.py    (build_header, build_camera_panel, build_dashboard_panel …)

emotion_detector.py  →  config.py
ui_components.py     →  config.py
session_manager.py   →  config.py
```

> All modules import constants only from `config.py`. To change any color,
> threshold, or setting — edit **only `config.py`**.

---

## 🧠 How It Works

1. `main.py` starts the Tkinter window and builds the UI via `ui_components.py`
2. On **Start**, `EmotionDetector.open_camera()` opens the webcam
3. `capture_loop()` runs on a background daemon thread:
   - Reads frames from the webcam
   - Detects faces using OpenCV Haar Cascade
   - Passes face ROIs to **DeepFace** for emotion analysis
   - Writes results into the shared `app_state` dictionary
4. The main thread's `_update_ui()` loop (every ~80 ms) reads `app_state` and refreshes all widgets
5. On **Stop**, `SessionManager.end()` shows a summary popup and appends a row to `session_logs.csv`

---

## 🎯 Emotions Classification

| Emotion | Category |
|---|---|
| 😄 Happy | ✅ Attentive |
| 😐 Neutral | ✅ Attentive |
| 😮 Surprise | ✅ Attentive |
| 😢 Sad | ⚠️ Distracted |
| 😠 Angry | ⚠️ Distracted |
| 😨 Fear | ⚠️ Distracted |
| 🤢 Disgust | ⚠️ Distracted |

---

## 📦 Libraries Used

| Library | Purpose |
|---|---|
| **OpenCV** | Video capture & Haar Cascade face detection |
| **DeepFace** | Pre-trained deep learning emotion recognition |
| **Tkinter** | Desktop GUI framework |
| **Matplotlib** | Embedded live bar chart |
| **Pillow (PIL)** | Image conversion for Tkinter display |
| **NumPy** | Array operations for frame processing |

---

## 🚀 Future Enhancements

- [ ] Multi-student / multi-face tracking
- [ ] PDF report generation
- [ ] Age & gender detection
- [ ] Email alert to teacher on distraction
- [ ] Database integration for long-term analytics

---

## 👨‍💻 Project By

**Deepak Chandra Pandey**
Final Year BCA
Department of Computer Science
Graphic Era Hill University
2026