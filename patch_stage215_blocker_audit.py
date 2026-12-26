
from pathlib import Path

path = Path(
    "controller/green_corridor_controller_stage2_15_diagnostic.py"
)

source = path.read_text(encoding="utf-8")

old = '''    def audit_blocker_conflict_occupancy(self):

        self.conflict_checks += 1

        occupied = self.lane_occupancy(
            self.combined_blocker_conflict_lanes()
        )

        if occupied:

            return False, occupied

        return True, []
'''

new = '''    def audit_blocker_conflict_occupancy(self):

        self.conflict_checks += 1

        lanes = self.combined_blocker_conflict_lanes()

        # Internal junction lanes always require strict clearance.
        internal_lanes = {
            lane for lane in lanes
            if lane.startswith(":")
        }

        occupied_internal = self.lane_occupancy(
            internal_lanes
        )

        if occupied_internal:
            return False, occupied_internal

        # External approach lanes must be protected by red signals.
        actual = traci.trafficlight.getRedYellowGreenState(
            self.TLS_ID
        )

        controlled = traci.trafficlight.getControlledLinks(
            self.TLS_ID
        )

        for lane in sorted(lanes - internal_lanes):

            try:
                vehicles = traci.lane.getLastStepVehicleIDs(
                    lane
                )
            except traci.TraCIException:
                continue

            if not vehicles:
                continue

            controlling_links = []

            for index, connections in enumerate(controlled):
                for connection in connections:
                    if connection and connection[0] == lane:
                        controlling_links.append(index)
                        break

            # Unknown approach lanes must never be assumed safe.
            if not controlling_links:
                return False, [
                    ("UNMAPPED_APPROACH", lane, vehicles)
                ]

            unsafe_links = [
                (index, actual[index])
                for index in controlling_links
                if actual[index] not in ("r", "R")
            ]

            if unsafe_links:
                return False, [
                    ("APPROACH_NOT_RED", lane, vehicles,
                     unsafe_links)
                ]

            print(
                f"[APPROACH AUDIT] lane={lane} "
                f"vehicles={vehicles} "
                f"controlling_links={controlling_links} "
                f"all_red=True"
            )

        return True, []
'''

if source.count(old) != 1:
    raise SystemExit(
        "ERROR: Expected audit function not found exactly once. "
        "No changes made."
    )

path.write_text(
    source.replace(old, new, 1),
    encoding="utf-8"
)

print(
    "SUCCESS: Blocker audit updated. "
    "Normal emergency audit and signal logic unchanged."
)
