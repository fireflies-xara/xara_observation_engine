from datetime import datetime
import uuid


class ZoneEventEngine:

    def __init__(self):

        self.person_zones = {}

    def update_zone(
        self,
        xara_id,
        current_zone
    ):

        events = []

        previous_zone = (
            self.person_zones.get(
                xara_id
            )
        )

        if previous_zone is None:

            self.person_zones[
                xara_id
            ] = current_zone

            events.append({

                "event_id":
                str(uuid.uuid4()),

                "event_type":
                "zone_entered",

                "timestamp":
                datetime.utcnow().isoformat(),

                "xara_id":
                xara_id,

                "zone":
                current_zone
            })

        elif previous_zone != current_zone:

            events.append({

                "event_id":
                str(uuid.uuid4()),

                "event_type":
                "zone_changed",

                "timestamp":
                datetime.utcnow().isoformat(),

                "xara_id":
                xara_id,

                "from_zone":
                previous_zone,

                "to_zone":
                current_zone
            })

            self.person_zones[
                xara_id
            ] = current_zone

        return events

    def remove_person(
        self,
        xara_id
    ):

        if xara_id not in self.person_zones:
            return None

        zone = self.person_zones[
            xara_id
        ]

        del self.person_zones[
            xara_id
        ]

        return {

            "event_id":
            str(uuid.uuid4()),

            "event_type":
            "zone_exited",

            "timestamp":
            datetime.utcnow().isoformat(),

            "xara_id":
            xara_id,

            "zone":
            zone
        }