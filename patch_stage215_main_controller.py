from pathlib import Path

main = Path(
    "controller/green_corridor_controller_stage2_15_mixed_traffic.py"
)

tested = Path(
    "controller/green_corridor_controller_stage2_15_diagnostic.py"
)

source = main.read_text(encoding="utf-8")
diagnostic = tested.read_text(encoding="utf-8")

# Extract verified audit method.
start = diagnostic.index(
    "    def audit_blocker_conflict_occupancy(self):"
)

end = diagnostic.index(
    "    # ==========================================",
    start
)

new_method = diagnostic[start:end]

# Replace existing method in main controller.
old_start = source.index(
    "    def audit_blocker_conflict_occupancy(self):"
)

old_end = source.index(
    "    # ==========================================",
    old_start
)

source = (
    source[:old_start]
    + new_method
    + source[old_end:]
)

# Replace initial ALL_RED_CLEARANCE check.
old_initial = """                required_lanes = (
                    self.combined_blocker_conflict_lanes()
                )

                occupied = self.lane_occupancy(
                    required_lanes
                )

                if occupied:
"""

new_initial = """                clear, occupied = (
                    self.audit_blocker_conflict_occupancy()
                )

                if not clear:
"""

if source.count(old_initial) != 1:
    raise SystemExit("Initial clearance block mismatch. No file written.")

source = source.replace(old_initial, new_initial, 1)

# Replace BLOCKER_RECOVERY_ALL_RED check.
old_recovery = """                occupied = self.lane_occupancy(
                    self.combined_blocker_conflict_lanes()
                )

                if occupied:
"""

new_recovery = """                clear, occupied = (
                    self.audit_blocker_conflict_occupancy()
                )

                if not clear:
"""

if source.count(old_recovery) != 1:
    raise SystemExit("Recovery clearance block mismatch. No file written.")

source = source.replace(old_recovery, new_recovery, 1)

main.write_text(source, encoding="utf-8")

print("SUCCESS: Main controller updated.")
print("Signal-aware audit installed.")
print("Initial and recovery clearance checks updated.")
print("Diagnostic logging excluded.")