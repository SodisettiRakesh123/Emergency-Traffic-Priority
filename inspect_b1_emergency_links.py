import traci

config = "simulation/config/green_corridor_emergency_test.sumocfg"

seen = set()

try:
    traci.start([
        "sumo",
        "-c", config,
        "--no-step-log", "true"
    ])

    print("\nB1 EMERGENCY MOVEMENT INSPECTION")
    print("=" * 45)

    while traci.simulation.getMinExpectedNumber() > 0:

        traci.simulationStep()

        for vehicle_id in traci.vehicle.getIDList():

            for tls in traci.vehicle.getNextTLS(vehicle_id):

                if tls[0] == "B1":

                    key = (vehicle_id, tls[1])

                    if key not in seen:
                        seen.add(key)

                        print(
                            f"Time: {traci.simulation.getTime():.1f}s | "
                            f"Vehicle: {vehicle_id} | "
                            f"B1 Link: {tls[1]} | "
                            f"Distance: {tls[2]:.1f}m"
                        )

    print("\nInspection completed.")

finally:
    if traci.isLoaded():
        traci.close()