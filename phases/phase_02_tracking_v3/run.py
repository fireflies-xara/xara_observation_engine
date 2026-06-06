import cv2
import time

from core.camera.realsense_manager import (
    RealSenseManager
)

from phases.phase_02_tracking_v3.tracker import (
    PersonTracker
)

from phases.phase_02_tracking_v3.session_manager import (
    SessionManager
)


def main():

    camera = RealSenseManager()

    camera.start()

    tracker = PersonTracker()

    session_manager = (
        SessionManager()
    )

    print(
        "[INFO] Session Engine Started"
    )

    while True:

        start_time = time.time()

        frame, depth_frame = (
            camera.get_frames()
        )

        if frame is None:
            continue

        results = tracker.track(
            frame
        )

        visible_tracks = set()

        if (
            results
            and
            len(results) > 0
        ):

            boxes = (
                results[0].boxes
            )

            if (
                boxes is not None
                and
                boxes.id is not None
            ):

                for box, track_id in zip(
                    boxes,
                    boxes.id
                ):

                    track_id = int(
                        track_id
                    )

                    visible_tracks.add(
                        track_id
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

                    event, session = (
                        session_manager
                        .update_track(
                            track_id
                        )
                    )

                    if (
                        event
                        ==
                        "entered"
                    ):

                        print(
                            f"[ENTER] "
                            f"{session['xara_id']}"
                        )

                    dwell_time = round(
                        time.time()
                        -
                        session[
                            "session_start"
                        ],
                        1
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
                        session[
                            "xara_id"
                        ],
                        (
                            x1,
                            y1 - 30
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"{dwell_time}s",
                        (
                            x1,
                            y1 - 10
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

        exited_sessions = (
            session_manager
            .cleanup_sessions()
        )

        for session in exited_sessions:

            print(
                f"[EXIT] "
                f"{session['xara_id']} "
                f"DWELL="
                f"{session['duration']}s"
            )

        fps = 1 / (
            time.time()
            - start_time
        )

        cv2.putText(
            frame,
            f"ACTIVE: "
            f"{session_manager.active_count()}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"FPS: {fps:.2f}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "XARA Session Engine",
            frame
        )

        if cv2.waitKey(1) == 27:
            break

    camera.stop()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()