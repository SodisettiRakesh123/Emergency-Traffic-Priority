from pathlib import Path

path = Path(
    "controller/green_corridor_controller_stage2_15_diagnostic.py"
)

source = path.read_text(encoding="utf-8")

old = """                required_lanes = (
                    self.combined_blocker_conflict_lanes()
                )

                occupied = self.lane_occupancy(
                    required_lanes
                )

                if occupied:
"""

new = """                clear, occupied = (
                    self.audit_blocker_conflict_occupancy()
                )

                if not clear:
"""

if source.count(old) != 1:
    raise SystemExit(
        f"Expected exactly one initial clearance block, found {source.count(old)}"
    )

source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")

print("SUCCESS: Initial all-red clearance now uses signal-aware audit.")