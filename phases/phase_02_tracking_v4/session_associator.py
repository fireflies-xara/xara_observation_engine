import time
import math


class SessionAssociator:

    def __init__(self):

        self.recently_lost = {}

        self.max_distance = 150

        self.max_time_gap = 2.0

    def mark_lost(
        self,
        xara_id,
        center_x,
        center_y
    ):

        self.recently_lost[xara_id] = {

            "center_x": center_x,

            "center_y": center_y,

            "lost_time": time.time()
        }

    def try_match(
        self,
        center_x,
        center_y
    ):

        now = time.time()

        best_match = None

        best_distance = 999999

        for xara_id, data in list(
            self.recently_lost.items()
        ):

            if (
                now - data["lost_time"]
            ) > self.max_time_gap:

                continue

            distance = math.sqrt(
                (
                    center_x
                    - data["center_x"]
                ) ** 2
                +
                (
                    center_y
                    - data["center_y"]
                ) ** 2
            )

            if (
                distance < self.max_distance
                and
                distance < best_distance
            ):

                best_match = xara_id

                best_distance = distance

        if best_match:

            del self.recently_lost[
                best_match
            ]

        return best_match

    def cleanup(self):

        now = time.time()

        for xara_id in list(
            self.recently_lost.keys()
        ):

            if (
                now
                -
                self.recently_lost[
                    xara_id
                ]["lost_time"]
            ) > self.max_time_gap:

                del self.recently_lost[
                    xara_id
                ]