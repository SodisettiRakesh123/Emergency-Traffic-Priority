import traci

SUMO = r"C:\Program Files\SUMO\bin\sumo.exe"

CONFIG = (
    r"simulation\config"
    r"\green_corridor_simultaneous_traffic_test.sumocfg"
)

VEHICLES = [
    "corridor_fire_1",
    "car1",
    "car2",
    "car3",
    "car4",
]

try:
    traci.start([
        SUMO,
        "-c",
        CONFIG,
        "--no-step-log",
        "true"
    ])

    for step in range(140):

        traci.simulationStep()

        current_time = traci.simulation.getTime()

        if current_time >= 85 and current_time % 5 == 0:

            print("\nTIME:", current_time)

            active = traci.vehicle.getIDList()

            for vehicle in VEHICLES:

                if vehicle not in active:
                    print(vehicle, "NOT IN SIMULATION")
                    continue

                print(
                    vehicle,
                    "ROAD:", traci.vehicle.getRoadID(vehicle),
                    "LANE:", traci.vehicle.getLaneID(vehicle),
                    "POS:", round(
                        traci.vehicle.getLanePosition(vehicle), 1
                    ),
                    "SPEED:", round(
                        traci.vehicle.getSpeed(vehicle), 2
                    ),
                    "NEXT:", traci.vehicle.getNextTLS(vehicle)
                )

finally:

    if traci.isLoaded():
        traci.close()