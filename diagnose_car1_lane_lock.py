import traci

CONFIG = "simulation/config/green_corridor_mixed_traffic_test.sumocfg"

traci.start([
    r"C:\Program Files\SUMO\bin\sumo.exe",
    "-c", CONFIG,
    "--no-step-log", "true"
])

locked = False
last_lane = None

try:
    for _ in range(100):
        traci.simulationStep()

        if "car1" in traci.vehicle.getIDList():
            if not locked:
                traci.vehicle.setLaneChangeMode("car1", 0)
                locked = True
                print("LANE CHANGE DISABLED FOR car1")

            lane = traci.vehicle.getLaneID("car1")

            if lane != last_lane:
                print(
                    "TIME:", traci.simulation.getTime(),
                    "| LANE:", lane,
                    "| POSITION:", round(
                        traci.vehicle.getLanePosition("car1"), 1
                    ),
                    "| SPEED:", round(traci.vehicle.getSpeed("car1"), 1)
                )
                last_lane = lane

finally:
    traci.close()