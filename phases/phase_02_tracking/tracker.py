from ultralytics import YOLO


class PersonTracker:

    def __init__(self):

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
            classes=[0],      # person class only
            conf=0.75,
            verbose=False
        )

        return results