from ultralytics import YOLO


YOLO_CLASS_TO_CATEGORY = {
    "car": "cars",
    "bus": "buses",
    "truck": "trucks",
    "motorcycle": "bikes",
    "bicycle": "bikes",
}


class VehicleDetector:
    def __init__(self, model_path, confidence_threshold=0.35):
        self.model = YOLO(str(model_path))
        self.confidence_threshold = confidence_threshold

    def detect(self, frame):
        results = self.model(frame, verbose=False)
        detections = []

        for result in results:
            names = result.names

            for box in result.boxes:
                class_id = int(box.cls[0].item())
                class_name = names[class_id]

                if class_name not in YOLO_CLASS_TO_CATEGORY:
                    continue

                confidence = float(box.conf[0].item())
                if confidence < self.confidence_threshold:
                    continue

                detections.append(
                    {
                        "class_name": class_name,
                        "category": YOLO_CLASS_TO_CATEGORY[class_name],
                        "confidence": confidence,
                        "bbox": [float(value) for value in box.xyxy[0].tolist()],
                    }
                )

        return detections
