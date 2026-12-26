
import traci

CONFIG = "simulation/config/green_corridor_mixed_traffic_test.sumocfg"

traci.start([
    r"C:\Program Files\SUMO\bin\sumo.exe",
    "-c", CONFIG,
    "--no-step-log", "true"
])

last_lane = None

try:
    for _ in range(100):
        traci.simulationStep()

        if "car1" in traci.vehicle.getIDList():
            lane = traci.vehicle.getLaneID("car1")
            position = traci.vehicle.getLanePosition("car1")
            speed = traci.vehicle.getSpeed("car1")

            if lane != last_lane:
                print(
                    "TIME:", traci.simulation.getTime(),
                    "| LANE:", lane,
                    "| POSITION:", round(position, 1),
                    "| SPEED:", round(speed, 1)
                )
                last_lane = lane

finally:
    traci.close()
