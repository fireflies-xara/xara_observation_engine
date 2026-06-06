import cv2
import time

from core.camera.realsense_manager import (
    RealSenseManager
)

from core.events.event_logger import (
    EventLogger
)

from phases.phase_01_detection.model_loader import (
    ModelLoader
)

from phases.phase_01_detection.detector import (
    PersonDetector
)

from phases.phase_01_detection.count_stabilizer import (
    CountStabilizer
)


def main():

    camera = RealSenseManager()

    camera.start()

    logger = EventLogger()

    model_loader = ModelLoader()

    model = model_loader.load_model()

    detector = PersonDetector(
        model,
        confidence_threshold=0.60,
        min_area=15000
    )

    stabilizer = CountStabilizer(
        buffer_size=30
    )

    previous_stable_count = -1

    while True:

        start_time = time.time()

        frame, depth_frame = (
            camera.get_frames()
        )

        if frame is None:
            continue

        detections = detector.detect(
            frame
        )

        current_count = len(
            detections
        )

        stable_count = (
            stabilizer.update(
                current_count
            )
        )

        if (
            stable_count is not None
            and
            stable_count != previous_stable_count
        ):

            logger.log_event(
                "person_count_changed",
                {
                    "person_count":
                    stable_count
                }
            )

            previous_stable_count = (
                stable_count
            )

        for detection in detections:

            x1, y1, x2, y2 = (
                detection["bbox"]
            )

            confidence = (
                detection["confidence"]
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"{confidence:.2f}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        fps = 1 / (
            time.time()
            - start_time
        )

        cv2.putText(
            frame,
            f"Current Count: {current_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        if stable_count is not None:

            cv2.putText(
                frame,
                f"Stable Count: {stable_count}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 0),
                2
            )

        cv2.putText(
            frame,
            f"FPS: {fps:.2f}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "XARA Detection Engine",
            frame
        )

        key = cv2.waitKey(1)

        if key == 27:
            break

    camera.stop()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()