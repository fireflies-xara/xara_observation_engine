import cv2
import time

from core.camera.realsense_manager import RealSenseManager

from phases.phase_02_tracking_v4.tracker import PersonTracker
from phases.phase_02_tracking_v4.tracker_validator import TrackValidator
from phases.phase_02_tracking_v4.session_manager import SessionManager
from phases.phase_03_zone_engine.zone_manager import ZoneManager
from phases.phase_03_zone_engine.zone_event_engine import ZoneEventEngine


def main():

    camera = RealSenseManager()

    camera.start()

    tracker = PersonTracker()

    validator = TrackValidator()

    session_manager = SessionManager()

    zone_manager = ZoneManager()

    zone_events = ZoneEventEngine()

    print(
        "[INFO] Zone Engine Started"
    )

    while True:

        frame, depth = (
            camera.get_frames()
        )

        if frame is None:
            continue

        results = tracker.track(frame)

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

                for box, track_id in zip(
                    boxes,
                    boxes.id
                ):

                    track_id = int(
                        track_id
                    )

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    center_x = int(
                        (x1 + x2) / 2
                    )

                    center_y = int(
                        (y1 + y2) / 2
                    )

                    confirmed = (
                        validator.update(
                            track_id
                        )
                    )

                    if (
                        not validator
                        .is_confirmed(
                            track_id
                        )
                    ):
                        continue

                    if (
                        session_manager
                        .get(track_id)
                        is None
                    ):

                        session, _ = (
                            session_manager
                            .create_or_reuse_session(
                                track_id,
                                center_x,
                                center_y
                            )
                        )

                    session_manager.update(
                        track_id,
                        center_x,
                        center_y
                    )

                    session = (
                        session_manager
                        .get(track_id)
                    )

                    xara_id = (
                        session[
                            "xara_id"
                        ]
                    )

                    zone = (
                        zone_manager
                        .get_zone(
                            center_x,
                            center_y
                        )
                    )

                    events = (
                        zone_events
                        .update_zone(
                            xara_id,
                            zone
                        )
                    )

                    for event in events:

                        print(
                            event
                        )

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0,255,0),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"{xara_id}",
                        (
                            x1,
                            y1 - 25
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0,255,255),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"{zone}",
                        (
                            x1,
                            y1 - 5
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255,255,255),
                        2
                    )

        for zone in zone_manager.get_all_zones():

            cv2.rectangle(
                frame,
                (
                    zone["x1"],
                    zone["y1"]
                ),
                (
                    zone["x2"],
                    zone["y2"]
                ),
                (255,0,0),
                2
            )

            cv2.putText(
                frame,
                zone["id"],
                (
                    zone["x1"] + 10,
                    zone["y1"] + 40
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255,0,0),
                2
            )

        cv2.imshow(
            "XARA Zone Engine",
            frame
        )

        if (
            cv2.waitKey(1)
            == 27
        ):
            break

    camera.stop()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()