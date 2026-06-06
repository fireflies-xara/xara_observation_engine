from collections import defaultdict
from collections import deque
import numpy as np


class zoneManager:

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
        """
        Smooth depth values using median history.
        """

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
        """
        Returns stable zone using hysteresis.
        """

        if distance <= 0:
            return "UNKNOWN"

        previous_zone = self.last_zone.get(
            track_id
        )

        # First zone assignment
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
        # HYSTERESIS LOGIC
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

        else:  # ZONE_C

            if distance < 5.8:
                zone = "ZONE_B"
            else:
                zone = "ZONE_C"

        self.last_zone[
            track_id
        ] = zone

        return zone

    def get_person_data(
        self,
        track_id,
        distance
    ):
        """
        Convenience method.
        """

        stable_distance = self.get_stable_distance(
            track_id,
            distance
        )

        zone = self.get_zone(
            track_id,
            stable_distance
        )

        return {
            "distance": stable_distance,
            "zone": zone
        }