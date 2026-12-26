import traci

SUMO = r"C:\Program Files\SUMO\bin\sumo.exe"
CONFIG = r"simulation\config\green_corridor_stage2_4_variable_speed_test.sumocfg"

try:
    traci.start([
        SUMO,
        "-c", CONFIG,
        "--no-step-log", "true"
    ])

    print("\nFIRE VEHICLE EVENT AUDIT")
    print("=" * 45)

    for step in range(300):
        traci.simulationStep()

        current_time = traci.simulation.getTime()

        starting = traci.simulation.getStartingTeleportIDList()
        ending = traci.simulation.getEndingTeleportIDList()
        arrived = traci.simulation.getArrivedIDList()

        for vehicle in starting:
            if vehicle == "corridor_fire_1":
                print("FIRE TELEPORT START:", current_time)

        for vehicle in ending:
            if vehicle == "corridor_fire_1":
                print("FIRE TELEPORT END:", current_time)

        for vehicle in arrived:
            if vehicle == "corridor_fire_1":
                print("FIRE ARRIVED:", current_time)

    print("\nEVENT AUDIT COMPLETED")

finally:
    traci.close()