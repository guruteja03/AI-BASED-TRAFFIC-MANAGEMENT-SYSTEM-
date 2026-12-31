# AI-Based Adaptive Traffic Management System

This project processes a prerecorded traffic video with OpenCV and YOLOv8, tracks detected vehicles, counts each vehicle once when it crosses a virtual line, calculates traffic density, and exposes adaptive signal timing stats to a React dashboard.

## Pipeline

```text
backend/traffic.mp4
  -> OpenCV frame processing
  -> YOLOv8 vehicle detection
  -> IoU vehicle tracking with track IDs
  -> virtual-line vehicle counting
  -> density calculation
  -> adaptive green signal timing
  -> React dashboard polling /get_stats
```

## Project Structure

```text
backend/
  app.py
  detector.py
  tracker.py
  traffic_logic.py
  traffic.mp4
  model/
    yolov8n.pt
  requirements.txt

frontend/
  index.html
  package.json
  package-lock.json
  postcss.config.js
  tailwind.config.js
  vite.config.js
  src/
    App.jsx
    index.css
    main.jsx
    components/
      Dashboard.jsx
      SignalCard.jsx
      StatsCard.jsx
```

## Backend

```powershell
cd ai_traffic_management\backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Backend URL:

```text
http://127.0.0.1:5000
```

## Frontend

```powershell
cd ai_traffic_management\frontend
npm install
npm run dev
```

Frontend URL:

```text
http://127.0.0.1:5173
```

## APIs

### GET `/health`

Returns backend processing status.

### GET `/get_stats`

```json
{
  "vehicle_count": 0,
  "cars": 0,
  "buses": 0,
  "trucks": 0,
  "bikes": 0,
  "current_detections": 0,
  "density": 0,
  "signal_status": "GREEN",
  "signal_duration": 30,
  "frames_processed": 0
}
```
