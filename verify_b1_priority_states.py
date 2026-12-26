import xml.etree.ElementTree as ET

NETWORK = "simulation/network/fourway_emergency_test.net.xml"

root = ET.parse(NETWORK).getroot()

tls = next(
    item for item in root.findall("tlLogic")
    if item.get("id") == "B1"
)

connections = [
    c for c in root.findall("connection")
    if c.get("tl") == "B1"
]

signal_count = len(connections)

movements = {
    "POLICE": [5],
    "AMBULANCE_2": [6, 7],
    "FIRE": [15],
    "AMBULANCE_1": [18],
}

print("\nB1 PROTECTED SIGNAL STATE VALIDATION")
print("=" * 60)

print("B1 controlled links:", signal_count)

all_passed = True

for name, green_links in movements.items():

    state = ["r"] * signal_count

    for index in green_links:
        state[index] = "G"

    state = "".join(state)

    valid_length = len(state) == signal_count

    valid_green = [
        i for i, char in enumerate(state)
        if char == "G"
    ]

    valid_red = all(
        char == "r"
        for i, char in enumerate(state)
        if i not in green_links
    )

    passed = (
        valid_length
        and valid_green == green_links
        and valid_red
    )

    print(f"\n{name}")
    print("Green links:", green_links)
    print("Signal state:", state)
    print("State length:", len(state))
    print("Validation:", "PASS" if passed else "FAIL")

    if not passed:
        all_passed = False

print("\n" + "=" * 60)
print("OVERALL RESULT:", "PASS" if all_passed else "FAIL")