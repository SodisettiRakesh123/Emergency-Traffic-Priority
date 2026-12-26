
from pathlib import Path
import re

controller = Path(
    "controller/green_corridor_controller_stage2_4_variable_speed.py"
)

source = controller.read_text(encoding="utf-8")

pattern = re.compile(
    r"(?s)                # ==================================\n"
    r"                # TEMPORARY POLICE DIAGNOSTICS\n"
    r"                # ==================================.*?"
    r"                if self\.emergency_has_passed\(\):"
)

replacement = '''                # ==================================
                # EXTENDED POLICE DIAGNOSTICS
                # ==================================

                if (
                    self.emergency_id == "corridor_police_1"
                    and int(now) % 5 == 0
                ):
                    police_id = self.emergency_id

                    if police_id in traci.vehicle.getIDList():

                        leader = traci.vehicle.getLeader(
                            police_id, 100
                        )

                        print("\\\\n[POLICE DEBUG]")
                        print("TIME:", round(now, 1))
                        print("ROAD:", traci.vehicle.getRoadID(police_id))
                        print("LANE:", traci.vehicle.getLaneID(police_id))
                        print("POSITION:", round(
                            traci.vehicle.getLanePosition(police_id), 2
                        ))
                        print("SPEED:", round(
                            traci.vehicle.getSpeed(police_id), 2
                        ))
                        print("ACCELERATION:", round(
                            traci.vehicle.getAcceleration(police_id), 2
                        ))
                        print("WAITING TIME:", round(
                            traci.vehicle.getWaitingTime(police_id), 2
                        ))
                        print("ROUTE INDEX:", traci.vehicle.getRouteIndex(police_id))
                        print("NEXT TLS:", traci.vehicle.getNextTLS(police_id))
                        print("B1 SIGNAL:", traci.trafficlight.getRedYellowGreenState("B1"))

                        if leader:
                            leader_id, leader_gap = leader
                            print("LEADER ID:", leader_id)
                            print("LEADER GAP:", round(leader_gap, 2))

                            if leader_id in traci.vehicle.getIDList():
                                print("LEADER ROAD:", traci.vehicle.getRoadID(leader_id))
                                print("LEADER LANE:", traci.vehicle.getLaneID(leader_id))
                                print("LEADER SPEED:", round(
                                    traci.vehicle.getSpeed(leader_id), 2
                                ))
                        else:
                            print("LEADER: NONE")

                        for lane_id in (
                            ":B1_5_0",
                            ":B1_11_0",
                            ":B1_11_1",
                        ):
                            print(
                                "LANE OCCUPANCY:",
                                lane_id,
                                traci.lane.getLastStepVehicleIDs(lane_id),
                            )

                        print(
                            "CONTROLLED LINK 5:",
                            traci.trafficlight.getControlledLinks("B1")[5],
                        )

                    else:
                        print(
                            "[POLICE DEBUG] Vehicle no longer in simulation"
                        )

                if self.emergency_has_passed():'''

updated, count = pattern.subn(replacement, source, count=1)

if count != 1:
    print("ERROR: Original diagnostic block not found.")
    print("Controller was NOT modified.")
else:
    backup = controller.with_name(
        "green_corridor_controller_stage2_4_before_extended_debug.py"
    )

    if not backup.exists():
        backup.write_text(source, encoding="utf-8")

    controller.write_text(updated, encoding="utf-8")

    print("SUCCESS: Extended police diagnostics inserted.")
    print("Backup:", backup)
