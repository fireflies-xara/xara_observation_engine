import time


class TrackRegistry:

    def __init__(self):

        self.tracks = {}

        self.confirmation_frames = 15

        self.exit_timeout = 5

    def update_track(
        self,
        tracker_id
    ):

        now = time.time()

        if tracker_id not in self.tracks:

            self.tracks[tracker_id] = {

                "frames_seen": 1,

                "confirmed": False,

                "first_seen": now,

                "last_seen": now
            }

            return None

        track = self.tracks[tracker_id]

        track["frames_seen"] += 1

        track["last_seen"] = now

        if (
            track["frames_seen"] >= self.confirmation_frames
            and
            not track["confirmed"]
        ):

            track["confirmed"] = True

            return "confirmed"

        return None

    def is_confirmed(
        self,
        tracker_id
    ):

        if tracker_id not in self.tracks:

            return False

        return self.tracks[
            tracker_id
        ]["confirmed"]

    def cleanup_tracks(self):

        now = time.time()

        exited_tracks = []

        for tracker_id in list(
            self.tracks.keys()
        ):

            track = self.tracks[
                tracker_id
            ]

            idle_time = (
                now
                - track["last_seen"]
            )

            if idle_time > self.exit_timeout:

                if track["confirmed"]:

                    exited_tracks.append(
                        tracker_id
                    )

                del self.tracks[
                    tracker_id
                ]

        return exited_tracks

    def active_count(self):

        confirmed_count = 0

        for track in self.tracks.values():

            if track["confirmed"]:

                confirmed_count += 1

        return confirmed_count