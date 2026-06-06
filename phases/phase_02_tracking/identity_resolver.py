import time
import math


class IdentityResolver:

    def __init__(self):

        self.person_counter = 0

        self.active_people = {}

        self.max_match_distance = 120

        self.max_match_time = 3

    def create_xara_id(self):

        self.person_counter += 1

        return f"XARA-{self.person_counter:05d}"

    def resolve(
        self,
        tracker_id,
        center_x,
        center_y
    ):

        now = time.time()

        best_match = None

        best_distance = 999999

        for xara_id, person in self.active_people.items():

            time_gap = (
                now
                - person["last_seen"]
            )

            if (
                time_gap
                > self.max_match_time
            ):
                continue

            dx = (
                center_x
                - person["x"]
            )

            dy = (
                center_y
                - person["y"]
            )

            distance = math.sqrt(
                dx * dx
                + dy * dy
            )

            if (
                distance
                < self.max_match_distance
                and
                distance
                < best_distance
            ):

                best_match = xara_id

                best_distance = distance

        if best_match:

            self.active_people[
                best_match
            ]["tracker_id"] = tracker_id

            self.active_people[
                best_match
            ]["x"] = center_x

            self.active_people[
                best_match
            ]["y"] = center_y

            self.active_people[
                best_match
            ]["last_seen"] = now

            return best_match

        xara_id = (
            self.create_xara_id()
        )

        self.active_people[
            xara_id
        ] = {

            "tracker_id":
            tracker_id,

            "x":
            center_x,

            "y":
            center_y,

            "last_seen":
            now
        }

        return xara_id

    def cleanup(self):

        now = time.time()

        expired = []

        for xara_id in list(
            self.active_people.keys()
        ):

            person = (
                self.active_people[
                    xara_id
                ]
            )

            if (
                now
                - person["last_seen"]
            ) > 10:

                expired.append(
                    xara_id
                )

                del self.active_people[
                    xara_id
                ]

        return expired