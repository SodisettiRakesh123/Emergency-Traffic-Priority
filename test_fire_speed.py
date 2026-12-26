import traci

SUMO = r"C:\Program Files\SUMO\bin\sumo.exe"
CONFIG = r"simulation\config\green_corridor_stage2_4_variable_speed_test.sumocfg"

try:
    traci.start([
        SUMO,
        "-c", CONFIG,
        "--no-step-log", "true"
    ])

    print("\nFIRE VEHICLE SPEED MEASUREMENT")
    print("=" * 40)

    for step in range(150):
        traci.simulationStep()

        if "corridor_fire_1" in traci.vehicle.getIDList():
            speed = traci.vehicle.getSpeed("corridor_fire_1")

            if speed > 0:
                print(
                    "TIME:", traci.simulation.getTime(),
                    "| SPEED:", round(speed, 2), "m/s"
                )

    print("\nMeasurement completed.")

finally:
    traci.close()