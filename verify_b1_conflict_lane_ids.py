import xml.etree.ElementTree as ET

NETWORK = "simulation/network/fourway_emergency_test.net.xml"

root = ET.parse(NETWORK).getroot()

network_lanes = {
    lane.get("id")
    for lane in root.findall(".//lane")
}

movement_lanes = {
    "POLICE": {
        "emergency": [":B1_5_0"],
        "conflicts": [":B1_11_0", ":B1_11_1"],
    },

    "AMBULANCE_2": {
        "emergency": [":B1_6_0", ":B1_6_1"],
        "conflicts": [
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
    },

    "FIRE": {
        "emergency": [":B1_15_0"],
        "conflicts": [":B1_1_0", ":B1_1_1"],
    },

    "AMBULANCE_1": {
        "emergency": [":B1_18_0"],
        "conflicts": [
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
    },
}

print("\nB1 CONFLICT LANE EXISTENCE VERIFICATION")
print("=" * 60)

all_passed = True

for movement, data in movement_lanes.items():

    emergency = data["emergency"]
    conflicts = data["conflicts"]

    missing_emergency = [
        lane for lane in emergency
        if lane not in network_lanes
    ]

    missing_conflicts = [
        lane for lane in conflicts
        if lane not in network_lanes
    ]

    passed = not missing_emergency and not missing_conflicts

    print(f"\n{movement}")
    print("Emergency lanes:", emergency)
    print("Conflict lane count:", len(conflicts))

    print("Emergency lanes:", "PASS" if not missing_emergency else missing_emergency)
    print("Conflict lanes:", "PASS" if not missing_conflicts else missing_conflicts)
    print("RESULT:", "PASS" if passed else "FAIL")

    if not passed:
        all_passed = False

print("\n" + "=" * 60)
print("OVERALL RESULT:", "PASS" if all_passed else "FAIL")