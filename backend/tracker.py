from itertools import count


IOU_THRESHOLD = 0.3
MAX_MISSED_FRAMES = 12


def calculate_iou(first_bbox, second_bbox):
    x1 = max(first_bbox[0], second_bbox[0])
    y1 = max(first_bbox[1], second_bbox[1])
    x2 = min(first_bbox[2], second_bbox[2])
    y2 = min(first_bbox[3], second_bbox[3])

    intersection_width = max(0.0, x2 - x1)
    intersection_height = max(0.0, y2 - y1)
    intersection_area = intersection_width * intersection_height

    first_area = max(0.0, first_bbox[2] - first_bbox[0]) * max(
        0.0, first_bbox[3] - first_bbox[1]
    )
    second_area = max(0.0, second_bbox[2] - second_bbox[0]) * max(
        0.0, second_bbox[3] - second_bbox[1]
    )
    union_area = first_area + second_area - intersection_area

    if union_area == 0:
        return 0.0

    return intersection_area / union_area


class VehicleTracker:
    def __init__(self):
        self.next_track_id = count(1)
        self.tracks = {}

    def update(self, detections):
        unmatched_track_ids = set(self.tracks)
        tracked_objects = []

        for detection in detections:
            track_id = self._match_track(detection["bbox"], unmatched_track_ids)

            if track_id is None:
                track_id = next(self.next_track_id)
            else:
                unmatched_track_ids.remove(track_id)

            self.tracks[track_id] = {
                "bbox": detection["bbox"],
                "class_name": detection["class_name"],
                "category": detection["category"],
                "confidence": detection["confidence"],
                "missed_frames": 0,
            }

            tracked_objects.append(
                {
                    "track_id": track_id,
                    "bbox": detection["bbox"],
                    "class_name": detection["class_name"],
                    "category": detection["category"],
                    "confidence": detection["confidence"],
                }
            )

        self._age_unmatched_tracks(unmatched_track_ids)
        return tracked_objects

    def _match_track(self, bbox, candidate_track_ids):
        best_track_id = None
        best_score = 0.0

        for track_id in candidate_track_ids:
            score = calculate_iou(bbox, self.tracks[track_id]["bbox"])
            if score > best_score:
                best_track_id = track_id
                best_score = score

        if best_score < IOU_THRESHOLD:
            return None

        return best_track_id

    def _age_unmatched_tracks(self, unmatched_track_ids):
        for track_id in list(unmatched_track_ids):
            self.tracks[track_id]["missed_frames"] += 1

            if self.tracks[track_id]["missed_frames"] > MAX_MISSED_FRAMES:
                del self.tracks[track_id]
