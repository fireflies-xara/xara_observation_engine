import time


class SessionManager:

    def __init__(self):

        self.session_counter = 0

        self.active_sessions = {}

        self.exit_timeout = 5

    def create_xara_id(self):

        self.session_counter += 1

        return (
            f"XARA-{self.session_counter:05d}"
        )

    def update_track(
        self,
        tracker_id
    ):

        now = time.time()

        if tracker_id not in self.active_sessions:

            xara_id = (
                self.create_xara_id()
            )

            self.active_sessions[
                tracker_id
            ] = {

                "xara_id":
                xara_id,

                "tracker_id":
                tracker_id,

                "session_start":
                now,

                "last_seen":
                now,

                "state":
                "ACTIVE"
            }

            return (
                "entered",
                self.active_sessions[
                    tracker_id
                ]
            )

        self.active_sessions[
            tracker_id
        ]["last_seen"] = now

        return (
            None,
            self.active_sessions[
                tracker_id
            ]
        )

    def cleanup_sessions(self):

        now = time.time()

        exited = []

        for tracker_id in list(
            self.active_sessions.keys()
        ):

            session = (
                self.active_sessions[
                    tracker_id
                ]
            )

            idle_time = (
                now
                - session["last_seen"]
            )

            if (
                idle_time
                > self.exit_timeout
            ):

                duration = (
                    session["last_seen"]
                    -
                    session["session_start"]
                )

                exited.append({

                    "xara_id":
                    session["xara_id"],

                    "tracker_id":
                    tracker_id,

                    "duration":
                    round(
                        duration,
                        2
                    )
                })

                del self.active_sessions[
                    tracker_id
                ]

        return exited

    def active_count(self):

        return len(
            self.active_sessions
        )