import time
import math


class SessionManager:

    def __init__(self):

        self.session_counter = 0

        self.sessions = {}

        self.lost_sessions = {}

        self.exit_timeout = 5

        self.association_distance = 150

        self.association_timeout = 2

    def _create_xara_id(self):

        self.session_counter += 1

        return (
            f"XARA-{self.session_counter:05d}"
        )

    def create_or_reuse_session(
        self,
        track_id,
        center_x,
        center_y
    ):

        now = time.time()

        # already exists
        if track_id in self.sessions:

            return self.sessions[track_id], False

        # try reuse recently lost session

        best_match = None

        best_distance = 999999

        for lost_track_id, session in list(
            self.lost_sessions.items()
        ):

            time_gap = (
                now
                - session["lost_time"]
            )

            if (
                time_gap
                >
                self.association_timeout
            ):
                continue

            distance = math.sqrt(
                (
                    center_x
                    - session["center_x"]
                ) ** 2
                +
                (
                    center_y
                    - session["center_y"]
                ) ** 2
            )

            if (
                distance
                <
                self.association_distance
            ):

                if distance < best_distance:

                    best_distance = distance

                    best_match = lost_track_id

        if best_match:

            session = self.lost_sessions.pop(
                best_match
            )

            session["last_seen"] = now

            session["center_x"] = center_x

            session["center_y"] = center_y

            self.sessions[
                track_id
            ] = session

            return session, False

        # create brand new session

        xara_id = (
            self._create_xara_id()
        )

        session = {

            "xara_id":
            xara_id,

            "start_time":
            now,

            "last_seen":
            now,

            "center_x":
            center_x,

            "center_y":
            center_y
        }

        self.sessions[
            track_id
        ] = session

        return session, True

    def update(
        self,
        track_id,
        center_x,
        center_y
    ):

        if (
            track_id
            not in
            self.sessions
        ):
            return

        self.sessions[
            track_id
        ]["last_seen"] = time.time()

        self.sessions[
            track_id
        ]["center_x"] = center_x

        self.sessions[
            track_id
        ]["center_y"] = center_y

    def get(
        self,
        track_id
    ):

        return self.sessions.get(
            track_id
        )

    def cleanup(self):

        now = time.time()

        exited = []

        for track_id in list(
            self.sessions.keys()
        ):

            session = (
                self.sessions[
                    track_id
                ]
            )

            idle_time = (
                now
                - session["last_seen"]
            )

            # move to lost cache first

            if idle_time > 1:

                self.lost_sessions[
                    track_id
                ] = {

                    **session,

                    "lost_time": now
                }

                del self.sessions[
                    track_id
                ]

        # final exit

        for track_id in list(
            self.lost_sessions.keys()
        ):

            session = (
                self.lost_sessions[
                    track_id
                ]
            )

            if (
                now
                - session["lost_time"]
            ) > self.exit_timeout:

                duration = (
                    session["last_seen"]
                    -
                    session["start_time"]
                )

                exited.append({

                    "xara_id":
                    session["xara_id"],

                    "duration":
                    round(
                        duration,
                        2
                    )
                })

                del self.lost_sessions[
                    track_id
                ]

        return exited

    def active_count(self):

        return (
            len(self.sessions)
        )