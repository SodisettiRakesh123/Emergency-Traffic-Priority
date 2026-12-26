import traci

CONFIG = "simulation/config/green_corridor_emergency_test.sumocfg"

TLS_ID = "B1"

STATES = {
    "POLICE": "rrrrrGrrrrrrrrrrrrrr",
    "AMBULANCE_2": "rrrrrrGGrrrrrrrrrrrr",
    "FIRE": "rrrrrrrrrrrrrrrGrrrr",
    "AMBULANCE_1": "rrrrrrrrrrrrrrrrrrGr",
}

print("\nB1 RUNTIME PRIORITY STATE TEST")
print("=" * 60)

traci.start([
    "sumo",
    "-c",
    CONFIG,
    "--no-step-log",
    "true",
])

try:
    controlled_links = traci.trafficlight.getControlledLinks(TLS_ID)
    actual_count = len(controlled_links)

    print("TLS:", TLS_ID)
    print("Controlled links:", actual_count)

    all_passed = True

    for name, requested_state in STATES.items():

        if len(requested_state) != actual_count:
            print(f"\n{name}: FAIL - incorrect state length")
            all_passed = False
            continue

        traci.trafficlight.setRedYellowGreenState(
            TLS_ID,
            requested_state
        )

        actual_state = (
            traci.trafficlight.getRedYellowGreenState(TLS_ID)
        )

        passed = actual_state == requested_state

        print(f"\n{name}")
        print("Requested:", requested_state)
        print("Actual:   ", actual_state)
        print("Result:", "PASS" if passed else "FAIL")

        if not passed:
            all_passed = False

    print("\n" + "=" * 60)
    print("OVERALL RESULT:", "PASS" if all_passed else "FAIL")

finally:
    traci.close()