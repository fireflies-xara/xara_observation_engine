class PersonDetector:

    def __init__(
        self,
        model,
        confidence_threshold=0.60,
        min_area=15000
    ):

        self.model = model
        self.confidence_threshold = confidence_threshold
        self.min_area = min_area

    def detect(
        self,
        frame
    ):

        results = self.model(
            frame,
            classes=[0],
            verbose=False
        )

        valid_detections = []

        for box in results[0].boxes:

            confidence = float(
                box.conf[0]
            )

            if confidence < self.confidence_threshold:
                continue

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            width = x2 - x1
            height = y2 - y1

            area = width * height

            valid_detections.append({

                "bbox": [
                    x1,
                    y1,
                    x2,
                    y2
                ],

                "confidence":
                confidence
            })

        return valid_detections