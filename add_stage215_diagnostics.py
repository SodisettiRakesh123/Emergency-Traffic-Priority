from pathlib import Path

p = Path("controller/green_corridor_controller_stage2_15_diagnostic.py")
s = p.read_text(encoding="utf-8")

old = """            if vehicles:

                occupied.append(
                    (lane, vehicles)
                )
"""

new = """            if vehicles:

                for vehicle_id in vehicles:
                    try:
                        position = traci.vehicle.getLanePosition(vehicle_id)
                        lane_length = traci.lane.getLength(lane)
                        remaining = lane_length - position
                        print(
                            f"[DIAGNOSTIC] lane={lane} vehicle={vehicle_id} "
                            f"position={position:.2f}m "
                            f"lane_remaining={remaining:.2f}m"
                        )
                    except traci.TraCIException:
                        print(f"[DIAGNOSTIC] lane={lane} vehicle={vehicle_id} position unavailable")

                occupied.append(
                    (lane, vehicles)
                )
"""

if old not in s:
    raise SystemExit("ERROR: Target block not found. No changes made.")

p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("SUCCESS: Diagnostic logging added. Safety logic unchanged.")