from collections import defaultdict
from collections import deque
import numpy as np


class DistanceZoneManager:

    def __init__(self):

        self.distance_history = defaultdict(
            lambda: deque(maxlen=10)
        )

        self.last_zone = {}

    def get_stable_distance(
        self,
        track_id,
        distance
    ):

        if distance is None:
            return 0

        if distance <= 0:
            return 0

        self.distance_history[
            track_id
        ].append(distance)

        return float(
            np.median(
                self.distance_history[
                    track_id
                ]
            )
        )

    def get_zone(
        self,
        track_id,
        distance
    ):

        if distance <= 0:
            return "UNKNOWN"

        previous_zone = self.last_zone.get(
            track_id
        )

        if previous_zone is None:

            if distance < 3:
                zone = "ZONE_A"

            elif distance < 6:
                zone = "ZONE_B"

            else:
                zone = "ZONE_C"

            self.last_zone[
                track_id
            ] = zone

            return zone

        # -------------------------
        # HYSTERESIS
        # -------------------------

        if previous_zone == "ZONE_A":

            if distance > 3.2:
                zone = "ZONE_B"
            else:
                zone = "ZONE_A"

        elif previous_zone == "ZONE_B":

            if distance < 2.8:
                zone = "ZONE_A"

            elif distance > 6.2:
                zone = "ZONE_C"

            else:
                zone = "ZONE_B"

        else:

            if distance < 5.8:
                zone = "ZONE_B"
            else:
                zone = "ZONE_C"

        self.last_zone[
            track_id
        ] = zone

        return zone