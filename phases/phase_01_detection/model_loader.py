from ultralytics import YOLO


class ModelLoader:

    def __init__(self):

        self.model = None

    def load_model(self):

        self.model = YOLO(
            "yolo11n.pt"
        )

        print(
            "[INFO] YOLO11n Loaded"
        )

        return self.model