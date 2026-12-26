import traci

try:
    traci.start([
        "sumo",
        "-c",
        "simulation/config/green_corridor_emergency_test.sumocfg",
        "--no-step-log",
        "true"
    ])

    lanes = [
        lane for lane in traci.lane.getIDList()
        if lane.startswith(":B1_")
    ]

    occupied_steps = 0
    events = 0

    print("B1 JUNCTION OCCUPANCY MONITOR")
    print("Internal lanes:", len(lanes))

    while traci.simulation.getMinExpectedNumber() > 0:

        traci.simulationStep()

        occupied = []

        for lane in lanes:
            vehicles = traci.lane.getLastStepVehicleIDs(lane)

            if vehicles:
                occupied.append((lane, vehicles))

        if occupied:
            occupied_steps += 1

            for lane, vehicles in occupied:
                events += 1
                print(
                    "Time:", traci.simulation.getTime(),
                    "| Lane:", lane,
                    "| Vehicles:", vehicles
                )

    print("\nOCCUPANCY SUMMARY")
    print("Occupied simulation steps:", occupied_steps)
    print("Occupancy records:", events)

finally:
    traci.close()