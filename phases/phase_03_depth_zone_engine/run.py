import cv2
import time
import numpy as np

from core.camera.realsense_manager import RealSenseManager

from phases.phase_02_tracking_v4.tracker import PersonTracker
from phases.phase_02_tracking_v4.tracker_validator import TrackValidator
from phases.phase_02_tracking_v4.session_manager import SessionManager

from phases.phase_03_depth_zone_engine.distance_zone_manager import (
    DistanceZoneManager
)

from core.depth.depth_processor import DepthProcessor

def main():

    camera = RealSenseManager()
    camera.start()

    tracker = PersonTracker()

    validator = TrackValidator()

    session_manager = SessionManager()

    zone_manager = DistanceZoneManager()

    depth_processor = DepthProcessor()

    print(
        "[INFO] Depth Zone Engine Started"
    )

    while True:

        start_time = time.time()

        frame, depth_frame = (
            camera.get_frames()
        )

        if frame is None:
            continue

        person_count = 0

        total_confidence = 0

        results = tracker.track(frame)

        if results and len(results) > 0:

            boxes = results[0].boxes

            if boxes is not None:

                person_count = len(boxes)

            if (
                boxes is not None
                and boxes.id is not None
            ):

                for box, track_id in zip(
                    boxes,
                    boxes.id
                ):

                    track_id = int(track_id)

                    confidence = float(
                        box.conf[0]
                    )

                    total_confidence += confidence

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

                    # ==========================
                    # REALSENSE DISTANCE
                    # ==========================

                    raw_distance = (
                         depth_processor.get_person_distance(
                              depth_frame,
                              track_id,
                              (
                                   x1,
                                   y1,
                                   x2,
                                   y2
                                   )
                                   ))
                    
                    if raw_distance is None:
                        
                        raw_distance = 0

                    distance = (
                        zone_manager
                        .get_stable_distance(
                            track_id,
                            raw_distance
                        )
                    )

                    zone = (
                        zone_manager.get_zone(
                            track_id,
                            distance
                        )
                    )

                    print(
                        f"[TRACK {track_id}] "
                        f"RAW={raw_distance:.2f}m "
                        f"STABLE={distance:.2f}m "
                        f"ZONE={zone}"
                    )

                    # ==========================
                    # TRACK VALIDATION
                    # ==========================

                    confirmed = (
                        validator.update(
                            track_id
                        )
                    )

                    if (
                        confirmed
                        and
                        session_manager.get(
                            track_id
                        ) is None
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

                    # ==========================
                    # PERSON BOX
                    # ==========================

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.circle(
                        frame,
                        (
                            center_x,
                            center_y
                        ),
                        5,
                        (0, 0, 255),
                        -1
                    )

                    # ==========================
                    # PERSON DETAILS
                    # ==========================

                    cv2.putText(
                        frame,
                        session["xara_id"],
                        (
                            x1,
                            y1 - 145
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (0, 255, 255),
                        2
                    )

                    

                    cv2.putText(
                        frame,
                        f"Conf: {confidence:.2f}",
                        (
                            x1,
                            y1 - 95
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"Dist: {distance:.2f}m",
                        (
                            x1,
                            y1 - 70
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"Zone: {zone}",
                        (
                            x1,
                            y1 - 45
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"Dwell: {dwell_time:.1f}s",
                        (
                            x1,
                            y1 - 20
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

        validator.cleanup()

        exited_sessions = (
            session_manager.cleanup()
        )

        for session in exited_sessions:

            print(
                f"[EXIT] "
                f"{session['xara_id']} "
                f"DWELL="
                f"{session['duration']}s"
            )

        fps = 1 / max(
            (
                time.time()
                - start_time
            ),
            0.0001
        )

        avg_confidence = 0

        if person_count > 0:

            avg_confidence = (
                total_confidence
                / person_count
            )

        # ==========================
        # DASHBOARD PANEL
        # ==========================

        cv2.rectangle(
            frame,
            (10, 10),
            (500, 230),
            (40, 40, 40),
            -1
        )

        cv2.putText(
            frame,
            "XARA OBSERVATION ENGINE",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Persons Detected : {person_count}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Active Sessions : {session_manager.active_count()}",
            (20, 115),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"FPS : {fps:.1f}",
            (20, 150),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Avg Confidence : {avg_confidence:.2f}",
            (20, 185),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "XARA Depth Zone Engine",
            frame
        )

        key = cv2.waitKey(1)

        if key == 27:
            break

    camera.stop()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()