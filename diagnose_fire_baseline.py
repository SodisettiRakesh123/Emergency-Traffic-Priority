import traci

CONFIG = "simulation/config/green_corridor_mixed_traffic_test.sumocfg"
FIRE_ID = "corridor_fire_1"

traci.start([
    "sumo",
    "-c",
    CONFIG,
    "--no-step-log",
    "true"
])

print("\nFIRE VEHICLE BASELINE DIAGNOSTIC")
print("=" * 55)

try:
    for step in range(150):
        traci.simulationStep()

        if FIRE_ID in traci.vehicle.getIDList():
            road = traci.vehicle.getRoadID(FIRE_ID)

            if road == "A1B1":
                print(
                    "TIME:", traci.simulation.getTime(),
                    "| SPEED:", traci.vehicle.getSpeed(FIRE_ID),
                    "| POSITION:", traci.vehicle.getLanePosition(FIRE_ID),
                    "| LANE:", traci.vehicle.getLaneID(FIRE_ID)
                )

            elif road == "B1B0":
                print("FIRE ENTERED EXIT ROAD B1B0")
                break

finally:
    traci.close()

print("\nBASELINE DIAGNOSTIC FINISHED")