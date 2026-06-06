import json
import os
from datetime import datetime


class EventLogger:

    def __init__(self):

        self.log_file = "logs/events.jsonl"

        os.makedirs(
            os.path.dirname(self.log_file),
            exist_ok=True
        )

    def log_event(
        self,
        event_type,
        payload
    ):

        event = {

            "event_type": event_type,

            "timestamp":
            datetime.utcnow().isoformat(),

            "payload": payload
        }

        with open(
            self.log_file,
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                json.dumps(event)
                + "\n"
            )

        print(
            f"[EVENT] {event_type}"
        )