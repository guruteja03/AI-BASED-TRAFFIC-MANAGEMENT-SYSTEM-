from pathlib import Path
from threading import Condition, Lock, Thread
from time import sleep

import cv2
from flask import Flask, Response, jsonify
from flask_cors import CORS

from detector import VehicleDetector
from tracker import VehicleTracker
from traffic_logic import build_signal_state, calculate_density, empty_stats


BASE_DIR = Path(__file__).resolve().parent
VIDEO_PATH = BASE_DIR / "traffic.mp4"
MODEL_PATH = BASE_DIR / "model" / "yolov8n.pt"
COUNT_LINE_RATIO = 0.6
PROCESS_EVERY_N_FRAMES = 1
JPEG_QUALITY = 80

app = Flask(__name__)
CORS(app)

stats_lock = Lock()
frame_condition = Condition()
stats = empty_stats()
latest_frame = {
    "bytes": None,
    "sequence": 0,
}
processor_state = {
    "running": False,
    "completed": False,
    "error": None,
    "video": str(VIDEO_PATH),
    "model": str(MODEL_PATH),
}


def display_label(vehicle):
    if vehicle["category"] == "cars":
        return "Car"
    if vehicle["category"] == "buses":
        return "Bus"
    if vehicle["category"] == "trucks":
        return "Truck"
    return "Bike"


def center_y(bbox):
    return (bbox[1] + bbox[3]) / 2


def count_crossings(tracked_objects, previous_positions, counted_track_ids, line_y):
    new_counts = {"cars": 0, "buses": 0, "trucks": 0, "bikes": 0}

    for vehicle in tracked_objects:
        track_id = vehicle["track_id"]
        current_y = center_y(vehicle["bbox"])
        previous_y = previous_positions.get(track_id)

        if previous_y is not None and track_id not in counted_track_ids:
            crossed_down = previous_y < line_y <= current_y
            crossed_up = previous_y > line_y >= current_y

            if crossed_down or crossed_up:
                counted_track_ids.add(track_id)
                new_counts[vehicle["category"]] += 1

        previous_positions[track_id] = current_y

    active_track_ids = {vehicle["track_id"] for vehicle in tracked_objects}
    stale_track_ids = set(previous_positions) - active_track_ids
    for track_id in stale_track_ids:
        previous_positions.pop(track_id, None)

    return new_counts


def update_stats(tracked_objects, new_counts, frame_width, frame_height):
    global stats

    current_detections = len(tracked_objects)
    density = calculate_density(current_detections, frame_width, frame_height)
    signal = build_signal_state(density)

    with stats_lock:
        stats["cars"] += new_counts["cars"]
        stats["buses"] += new_counts["buses"]
        stats["trucks"] += new_counts["trucks"]
        stats["bikes"] += new_counts["bikes"]
        stats["vehicle_count"] = (
            stats["cars"] + stats["buses"] + stats["trucks"] + stats["bikes"]
        )
        stats["current_detections"] = current_detections
        stats["density"] = density
        stats["signal_status"] = signal["signal_status"]
        stats["signal_duration"] = signal["signal_duration"]
        stats["frames_processed"] += 1


def snapshot_stats():
    with stats_lock:
        return dict(stats)


def draw_label(frame, text, origin, background_color):
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.55
    thickness = 2
    text_size, baseline = cv2.getTextSize(text, font, font_scale, thickness)
    x, y = origin
    y = max(y, text_size[1] + 8)

    cv2.rectangle(
        frame,
        (x, y - text_size[1] - 8),
        (x + text_size[0] + 10, y + baseline + 4),
        background_color,
        -1,
    )
    cv2.putText(
        frame,
        text,
        (x + 5, y - 4),
        font,
        font_scale,
        (255, 255, 255),
        thickness,
        cv2.LINE_AA,
    )


def annotate_frame(frame, tracked_objects, line_y, current_stats):
    annotated = frame.copy()

    cv2.line(
        annotated,
        (0, line_y),
        (annotated.shape[1], line_y),
        (45, 212, 191),
        2,
    )

    for vehicle in tracked_objects:
        x1, y1, x2, y2 = [int(value) for value in vehicle["bbox"]]
        label = f"{display_label(vehicle)} #{vehicle['track_id']}"
        color = (45, 212, 191)

        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
        draw_label(annotated, label, (x1, y1 - 8), color)

    overlay_lines = [
        f"Vehicle Count: {current_stats['vehicle_count']}",
        f"Density: {current_stats['density']}%",
        f"Signal: {current_stats['signal_status']} ({current_stats['signal_duration']}s)",
    ]

    panel_x = 16
    panel_y = 18
    panel_width = 330
    panel_height = 112
    cv2.rectangle(
        annotated,
        (panel_x, panel_y),
        (panel_x + panel_width, panel_y + panel_height),
        (15, 23, 42),
        -1,
    )
    cv2.rectangle(
        annotated,
        (panel_x, panel_y),
        (panel_x + panel_width, panel_y + panel_height),
        (45, 212, 191),
        2,
    )

    for index, line in enumerate(overlay_lines):
        cv2.putText(
            annotated,
            line,
            (panel_x + 16, panel_y + 34 + (index * 30)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

    return annotated


def publish_frame(frame):
    success, buffer = cv2.imencode(
        ".jpg",
        frame,
        [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY],
    )
    if not success:
        return

    with frame_condition:
        latest_frame["bytes"] = buffer.tobytes()
        latest_frame["sequence"] += 1
        frame_condition.notify_all()


def generate_video_stream():
    last_sequence = -1

    while True:
        with frame_condition:
            frame_condition.wait_for(
                lambda: latest_frame["sequence"] != last_sequence
                or processor_state["error"] is not None,
                timeout=5,
            )

            if processor_state["error"] is not None:
                return

            frame_bytes = latest_frame["bytes"]
            last_sequence = latest_frame["sequence"]

        if frame_bytes is None:
            continue

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )


def process_video():
    if not VIDEO_PATH.exists():
        processor_state["error"] = f"Video file not found: {VIDEO_PATH}"
        return

    if not MODEL_PATH.exists():
        processor_state["error"] = f"YOLO model not found: {MODEL_PATH}"
        return

    detector = VehicleDetector(MODEL_PATH)
    tracker = VehicleTracker()
    previous_positions = {}
    counted_track_ids = set()
    frame_index = 0

    capture = cv2.VideoCapture(str(VIDEO_PATH))
    if not capture.isOpened():
        processor_state["error"] = f"Unable to open video: {VIDEO_PATH}"
        return

    fps = capture.get(cv2.CAP_PROP_FPS) or 25
    delay_seconds = max((PROCESS_EVERY_N_FRAMES / fps), 0.01)

    processor_state["running"] = True
    processor_state["completed"] = False
    processor_state["error"] = None

    try:
        while True:
            success, frame = capture.read()
            if not success:
                break

            frame_index += 1
            if frame_index % PROCESS_EVERY_N_FRAMES != 0:
                continue

            height, width = frame.shape[:2]
            line_y = int(height * COUNT_LINE_RATIO)
            detections = detector.detect(frame)
            tracked_objects = tracker.update(detections)
            new_counts = count_crossings(
                tracked_objects, previous_positions, counted_track_ids, line_y
            )
            update_stats(tracked_objects, new_counts, width, height)
            annotated_frame = annotate_frame(
                frame,
                tracked_objects,
                line_y,
                snapshot_stats(),
            )
            publish_frame(annotated_frame)
            sleep(delay_seconds)
    except Exception as exc:
        processor_state["error"] = str(exc)
    finally:
        capture.release()
        processor_state["running"] = False
        processor_state["completed"] = processor_state["error"] is None


def start_processor():
    thread = Thread(target=process_video, daemon=True)
    thread.start()


@app.get("/health")
def health():
    return jsonify(
        {
            "status": "ok" if processor_state["error"] is None else "error",
            "processor": processor_state,
        }
    )


@app.get("/get_stats")
def get_stats():
    with stats_lock:
        return jsonify(dict(stats))


@app.get("/video_feed")
def video_feed():
    return Response(
        generate_video_stream(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


start_processor()


if __name__ == "__main__":
    app.run(debug=True, threaded=True, use_reloader=False)
