LOW_TRAFFIC_GREEN_SECONDS = 15
MEDIUM_TRAFFIC_GREEN_SECONDS = 30
HIGH_TRAFFIC_GREEN_SECONDS = 60

LOW_DENSITY_THRESHOLD = 30
HIGH_DENSITY_THRESHOLD = 70
MAX_VISIBLE_VEHICLES = 25


def empty_stats():
    return {
        "vehicle_count": 0,
        "cars": 0,
        "buses": 0,
        "trucks": 0,
        "bikes": 0,
        "current_detections": 0,
        "density": 0,
        "signal_status": "GREEN",
        "signal_duration": MEDIUM_TRAFFIC_GREEN_SECONDS,
        "frames_processed": 0,
    }


def calculate_density(current_detections, frame_width, frame_height):
    if frame_width <= 0 or frame_height <= 0:
        return 0

    density = (current_detections / MAX_VISIBLE_VEHICLES) * 100
    return int(max(0, min(100, round(density))))


def build_signal_state(density):
    if density < LOW_DENSITY_THRESHOLD:
        duration = LOW_TRAFFIC_GREEN_SECONDS
    elif density < HIGH_DENSITY_THRESHOLD:
        duration = MEDIUM_TRAFFIC_GREEN_SECONDS
    else:
        duration = HIGH_TRAFFIC_GREEN_SECONDS

    return {
        "signal_status": "GREEN",
        "signal_duration": duration,
    }
