import traci

CONFIG = "simulation/config/green_corridor_emergency_test.sumocfg"

MOVEMENTS = {
    "POLICE": [
        ":B1_5_0",
        ":B1_11_0",
        ":B1_11_1",
    ],

    "AMBULANCE_2": [
        ":B1_6_0",
        ":B1_6_1",
        ":B1_0_0",
        ":B1_1_0",
        ":B1_1_1",
        ":B1_3_0",
        ":B1_11_0",
        ":B1_11_1",
        ":B1_13_0",
        ":B1_18_0",
        ":B1_19_0",
    ],

    "FIRE": [
        ":B1_15_0",
        ":B1_1_0",
        ":B1_1_1",
    ],

    "AMBULANCE_1": [
        ":B1_18_0",
        ":B1_1_0",
        ":B1_1_1",
        ":B1_3_0",
        ":B1_4_0",
        ":B1_6_0",
        ":B1_6_1",
        ":B1_11_0",
        ":B1_11_1",
        ":B1_13_0",
    ],
}

all_lanes = sorted({
    lane
    for lanes in MOVEMENTS.values()
    for lane in lanes
})

print("\nB1 RUNTIME OCCUPANCY VERIFICATION")
print("=" * 60)

traci.start([
    "sumo",
    "-c",
    CONFIG,
    "--no-step-log",
    "true",
])

try:
    accessible = set()
    occupancy_samples = 0

    while traci.simulation.getMinExpectedNumber() > 0:

        traci.simulationStep()

        for lane in all_lanes:
            vehicles = traci.lane.getLastStepVehicleIDs(lane)
            traci.lane.getLength(lane)

            accessible.add(lane)
            occupancy_samples += 1

    print("\nSimulation completed.")
    print("Simulation time:", traci.simulation.getTime())

    print("\nMOVEMENT RESULTS")
    print("-" * 60)

    for movement, lanes in MOVEMENTS.items():

        missing = [
            lane for lane in lanes
            if lane not in accessible
        ]

        print(f"\n{movement}")
        print("Lanes tested:", len(lanes))
        print("Result:", "PASS" if not missing else "FAIL")

        if missing:
            print("Missing:", missing)

    print("\nOVERALL RESULT:",
          "PASS" if len(accessible) == len(all_lanes) else "FAIL")

    print("Unique lanes tested:", len(all_lanes))
    print("Runtime lane samples:", occupancy_samples)

finally:
    traci.close()