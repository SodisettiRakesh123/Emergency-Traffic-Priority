
import traci

CONFIG = "simulation/config/green_corridor_mixed_traffic_test.sumocfg"

EXPECTED_VEHICLES = {
    "corridor_ambulance_1": ["A0A1", "A1B1", "B1B2", "B2C2"],
    "corridor_ambulance_2": ["C0C1", "C1B1", "B1A1", "A1A2"],
    "corridor_fire_1": ["A2A1", "A1B1", "B1B0", "B0C0"],
    "corridor_police_1": ["C2C1", "C1B1", "B1B2", "B2A2"],
}

observed_edges = {v: [] for v in EXPECTED_VEHICLES}
arrival_times = {}

print("\nGREEN CORRIDOR JOURNEY VERIFICATION")

traci.start(["sumo", "-c", CONFIG])

try:
    while traci.simulation.getMinExpectedNumber() > 0:

        traci.simulationStep()

        active = set(traci.vehicle.getIDList())

        for vehicle_id in EXPECTED_VEHICLES:

            if vehicle_id not in active:
                continue

            road = traci.vehicle.getRoadID(vehicle_id)

            if road.startswith(":"):
                continue

            if (
                not observed_edges[vehicle_id]
                or observed_edges[vehicle_id][-1] != road
            ):
                observed_edges[vehicle_id].append(road)

        for vehicle_id in traci.simulation.getArrivedIDList():
            if vehicle_id in EXPECTED_VEHICLES:
                arrival_times[vehicle_id] = traci.simulation.getTime()

finally:
    traci.close()

print("\n========== VERIFICATION RESULTS ==========")

for vehicle_id, expected in EXPECTED_VEHICLES.items():

    actual = observed_edges[vehicle_id]

    passed = all(edge in actual for edge in expected)

    print("\nVEHICLE:", vehicle_id)
    print("EXPECTED:", " -> ".join(expected))
    print("OBSERVED:", " -> ".join(actual))
    print("ALL EXPECTED EDGES OBSERVED:", passed)

    if vehicle_id in arrival_times:
        print("ARRIVAL TIME:", arrival_times[vehicle_id])
    else:
        print("ARRIVAL TIME: NOT RECORDED")

    print("JOURNEY STATUS:",
          "COMPLETED" if passed and vehicle_id in arrival_times
          else "INCOMPLETE")
