import time


class TrackManager:

    def __init__(self):

        self.track_candidates = {}

        self.confirmed_tracks = {}

        self.confirmation_frames = 15

    def update_track(
        self,
        track_id
    ):

        current_time = time.time()

        if track_id not in self.track_candidates:

            self.track_candidates[
                track_id
            ] = {

                "frames_seen": 1,

                "first_seen":
                current_time,

                "last_seen":
                current_time
            }

            return None

        candidate = (
            self.track_candidates[
                track_id
            ]
        )

        candidate[
            "frames_seen"
        ] += 1

        candidate[
            "last_seen"
        ] = current_time

        if (
            candidate[
                "frames_seen"
            ]
            >= self.confirmation_frames
        ):

            if (
                track_id
                not in
                self.confirmed_tracks
            ):

                self.confirmed_tracks[
                    track_id
                ] = candidate

                return "confirmed"

        return None

    def cleanup_tracks(
        self,
        timeout=2
    ):

        current_time = time.time()

        exited_tracks = []

        for track_id in list(
            self.confirmed_tracks.keys()
        ):

            last_seen = (
                self.confirmed_tracks[
                    track_id
                ]["last_seen"]
            )

            if (
                current_time
                - last_seen
            ) > timeout:

                exited_tracks.append(
                    track_id
                )

                del self.confirmed_tracks[
                    track_id
                ]

                if (
                    track_id
                    in
                    self.track_candidates
                ):

                    del self.track_candidates[
                        track_id
                    ]

        return exited_tracks

    def get_active_tracks(self):

        return list(
            self.confirmed_tracks.keys()
        )