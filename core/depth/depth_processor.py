import numpy as np


class DepthProcessor:

    def __init__(self):
        self.depth_history = {}

    def get_person_distance(
        self,
        depth_frame,
        track_id,
        bbox
    ):

        x1, y1, x2, y2 = bbox

        width = x2 - x1
        height = y2 - y1

        roi_y1 = max(
            0,
            int(y1 + height * 0.45)
        )

        roi_y2 = int(
            y1 + height * 0.75
        )

        roi_x1 = max(
            0,
            int(x1 + width * 0.25)
        )

        roi_x2 = int(
            x2 - width * 0.25
        )

        samples = []

        for x in range(
            roi_x1,
            roi_x2,
            5
        ):
            for y in range(
                roi_y1,
                roi_y2,
                5
            ):

                try:

                    d = depth_frame.get_distance(
                        x,
                        y
                    )

                    if 0.3 < d < 20:
                        samples.append(d)

                except:
                    pass

        if len(samples) < 5:
            return None

        current_depth = float(
            np.median(samples)
        )

        if track_id in self.depth_history:

            previous = self.depth_history[
                track_id
            ]

            current_depth = (
                previous * 0.7
                +
                current_depth * 0.3
            )

        self.depth_history[
            track_id
        ] = current_depth

        return round(
            current_depth,
            2
        )