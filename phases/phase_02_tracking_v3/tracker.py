from ultralytics import YOLO


class PersonTracker:

    def __init__(self):

        print(
            "[INFO] Loading YOLO11"
        )

        self.model = YOLO(
            "yolo11n.pt"
        )

    def track(
        self,
        frame
    ):

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="botsort.yaml",
            classes=[0],
            conf=0.65,
            verbose=False
        )

        return results