import time


class TrackValidator:

    def __init__(self):

        self.candidates = {}

        self.confirmed_tracks = {}

        self.required_frames = 15

    def update(
        self,
        track_id
    ):

        now = time.time()

        if track_id not in self.candidates:

            self.candidates[
                track_id
            ] = {

                "frames_seen": 1,

                "first_seen": now,

                "last_seen": now
            }

            return False

        candidate = (
            self.candidates[
                track_id
            ]
        )

        candidate[
            "frames_seen"
        ] += 1

        candidate[
            "last_seen"
        ] = now

        if (
            candidate[
                "frames_seen"
            ]
            >= self.required_frames
        ):

            self.confirmed_tracks[
                track_id
            ] = candidate

            return True

        return False

    def is_confirmed(
        self,
        track_id
    ):

        return (
            track_id
            in
            self.confirmed_tracks
        )

    def cleanup(self):

        now = time.time()

        for track_id in list(
            self.candidates.keys()
        ):

            candidate = (
                self.candidates[
                    track_id
                ]
            )

            idle_time = (
                now
                - candidate[
                    "last_seen"
                ]
            )

            if idle_time > 3:

                del self.candidates[
                    track_id
                ]