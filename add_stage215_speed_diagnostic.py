from pathlib import Path

path = Path(
    "controller/green_corridor_controller_stage2_15_diagnostic.py"
)

source = path.read_text(encoding="utf-8")

old = '''                        position = traci.vehicle.getLanePosition(vehicle_id)
                        lane_length = traci.lane.getLength(lane)
                        remaining = lane_length - position
                        print(
                            f"[DIAGNOSTIC] lane={lane} vehicle={vehicle_id} "
                            f"position={position:.2f}m "
                            f"lane_remaining={remaining:.2f}m"
                        )'''

new = '''                        position = traci.vehicle.getLanePosition(vehicle_id)
                        lane_length = traci.lane.getLength(lane)
                        remaining = lane_length - position
                        speed = traci.vehicle.getSpeed(vehicle_id)
                        print(
                            f"[DIAGNOSTIC] lane={lane} vehicle={vehicle_id} "
                            f"position={position:.2f}m "
                            f"lane_remaining={remaining:.2f}m "
                            f"speed={speed:.2f}m/s"
                        )'''

if old not in source:
    raise SystemExit("ERROR: Expected diagnostic code not found. No changes made.")

path.write_text(source.replace(old, new, 1), encoding="utf-8")

print("SUCCESS: Speed diagnostic added. Signal and safety logic unchanged.")