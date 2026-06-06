from collections import Counter


class CountStabilizer:

    def __init__(
        self,
        buffer_size=30
    ):

        self.buffer_size = buffer_size

        self.count_buffer = []

    def update(
        self,
        current_count
    ):

        self.count_buffer.append(
            current_count
        )

        if len(
            self.count_buffer
        ) > self.buffer_size:

            self.count_buffer.pop(0)

        if len(
            self.count_buffer
        ) < self.buffer_size:

            return None

        counter = Counter(
            self.count_buffer
        )

        stable_count = counter.most_common(
            1
        )[0][0]

        return stable_count