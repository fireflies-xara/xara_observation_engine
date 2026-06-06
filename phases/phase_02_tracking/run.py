import cv2
import time

from core.camera.realsense_manager import (
    RealSenseManager
)

from core.events.event_logger import (
    EventLogger
)

from phases.phase_02_tracking.tracker import (
    PersonTracker
)

from phases.phase_02_tracking.track_registry import (
    TrackRegistry
)


def main():

    camera = RealSenseManager()

    camera.start()

    logger = EventLogger()

    tracker = PersonTracker()

    registry = TrackRegistry()

    while True:

        start_time = time.time()

        frame, depth_frame = (
            camera.get_frames()
        )

        if frame is None:
            continue

        frame_h, frame_w = (
            frame.shape[:2]
        )

        results = tracker.track(
            frame
        )

        if (
            results
            and
            len(results) > 0
        ):

            boxes = results[0].boxes

            if (
                boxes is not None
                and
                boxes.id is not None
            ):

                for box, tracker_id in zip(
                    boxes,
                    boxes.id
                ):

                    tracker_id = int(
                        tracker_id
                    )

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    width = x2 - x1
                    height = y2 - y1

                    area = (
                        width * height
                    )

                    frame_area = (
                        frame_w
                        * frame_h
                    )

                    # reject tiny detections

                    if area < 15000:

                        continue

                    # reject giant detections

                    if (
                        area
                        >
                        frame_area
                        * 0.85
                    ):

                        continue

                    event = (
                        registry
                        .update_track(
                            tracker_id
                        )
                    )

                    if (
                        event
                        ==
                        "confirmed"
                    ):

                        logger.log_event(
                            "person_confirmed",
                            {
                                "tracker_id":
                                tracker_id
                            }
                        )

                    confirmed = (
                        registry
                        .is_confirmed(
                            tracker_id
                        )
                    )

                    color = (
                        (0, 255, 0)
                        if confirmed
                        else
                        (0, 165, 255)
                    )

                    label = (
                        f"ID:{tracker_id}"
                        if confirmed
                        else
                        f"CAND:{tracker_id}"
                    )

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        color,
                        2
                    )

                    cv2.putText(
                        frame,
                        label,
                        (
                            x1,
                            y1 - 10
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        color,
                        2
                    )

        exited_tracks = (
            registry.cleanup_tracks()
        )

        for tracker_id in exited_tracks:

            logger.log_event(
                "person_exited",
                {
                    "tracker_id":
                    tracker_id
                }
            )

        fps = 1 / (
            time.time()
            - start_time
        )

        cv2.putText(
            frame,
            f"Active Persons: {registry.active_count()}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"FPS: {fps:.2f}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "XARA Tracking V2.1",
            frame
        )

        key = cv2.waitKey(1)

        if key == 27:
            break

    camera.stop()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()