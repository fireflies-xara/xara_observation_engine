import cv2
import time

from core.camera.realsense_manager import RealSenseManager

from phases.phase_02_tracking_v4.tracker import PersonTracker
from phases.phase_02_tracking_v4.tracker_validator import TrackValidator
from phases.phase_02_tracking_v4.session_manager import SessionManager


def main():

    camera = RealSenseManager()
    camera.start()

    tracker = PersonTracker()

    validator = TrackValidator()

    session_manager = SessionManager()

    print("[INFO] Tracking V4 Started")

    while True:

        start_time = time.time()

        frame, depth_frame = camera.get_frames()

        if frame is None:
            continue

        results = tracker.track(frame)

        if results and len(results) > 0:

            boxes = results[0].boxes

            if boxes is not None and boxes.id is not None:

                for box, track_id in zip(
                    boxes,
                    boxes.id
                ):

                    track_id = int(track_id)

                    # ---------------------------
                    # Extract bbox FIRST
                    # ---------------------------

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    width = x2 - x1
                    height = y2 - y1

                    area = width * height

                    center_x = int(
                        (x1 + x2) / 2
                    )

                    center_y = int(
                        (y1 + y2) / 2
                    )

                    # ---------------------------
                    # Track validation
                    # ---------------------------

                    confirmed = validator.update(
                        track_id
                    )

                    if (
                        confirmed
                        and
                        session_manager.get(track_id)
                        is None
                    ):

                        session, is_new = (
                            session_manager
                            .create_or_reuse_session(
                                track_id,
                                center_x,
                                center_y
                            )
                        )

                        if is_new:

                            print(
                                f"[ENTER] "
                                f"{session['xara_id']}"
                            )

                    if not validator.is_confirmed(
                        track_id
                    ):
                        continue

                    session_manager.update(
                        track_id,
                        center_x,
                        center_y
                    )

                    session = (
                        session_manager.get(
                            track_id
                        )
                    )

                    if session is None:
                        continue

                    dwell_time = round(
                        time.time()
                        -
                        session["start_time"],
                        1
                    )

                    # ---------------------------
                    # Draw bbox
                    # ---------------------------

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        session["xara_id"],
                        (
                            x1,
                            y1 - 30
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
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
                        0.7,
                        (255, 255, 255),
                        2
                    )

        # ---------------------------
        # Cleanup
        # ---------------------------

        validator.cleanup()

        exited_sessions = (
            session_manager.cleanup()
        )

        for session in exited_sessions:

            print(
                f"[EXIT] "
                f"{session['xara_id']} "
                f"DWELL={session['duration']}s"
            )

        # ---------------------------
        # FPS
        # ---------------------------

        fps = 1 / max(
            (
                time.time()
                - start_time
            ),
            0.0001
        )

        cv2.putText(
            frame,
            f"ACTIVE: {session_manager.active_count()}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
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
            "XARA Tracking V4",
            frame
        )

        key = cv2.waitKey(1)

        if key == 27:
            break

    camera.stop()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()