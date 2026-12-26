
import traci

CONFIG = "simulation/config/green_corridor_emergency_test.sumocfg"

try:
    traci.start([
        "sumo",
        "-c", CONFIG,
        "--no-step-log", "true"
    ])

    print("\nAMBULANCE B1 APPROACH MONITOR")
    print("TIME | VEHICLE | LINK | DISTANCE | SIGNAL")

    while (
        traci.simulation.getMinExpectedNumber() > 0
        and traci.simulation.getTime() < 240
    ):
        traci.simulationStep()

        for vehicle in traci.vehicle.getIDList():

            if traci.vehicle.getTypeID(vehicle) != "ambulance":
                continue

            for tls in traci.vehicle.getNextTLS(vehicle):

                tls_id, link, distance, signal = tls

                if tls_id == "B1" and link == 18:

                    print(
                        "{:.1f} | {} | {} | {:.2f}m | {}".format(
                            traci.simulation.getTime(),
                            vehicle,
                            link,
                            distance,
                            signal
                        )
                    )

                    break

finally:
    if traci.isLoaded():
        traci.close()

print("\nMONITORING COMPLETED")
