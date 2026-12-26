import xml.etree.ElementTree as ET

path = "simulation/network/fourway_emergency_test.net.xml"
root = ET.parse(path).getroot()

connections = root.findall("connection")

internal_graph = {}

for c in connections:
    source = c.get("from")
    target = c.get("to")

    if source and source.startswith(":"):
        internal_graph.setdefault(source, []).append(target)


def get_internal_path(start):
    result = []
    visited = set()
    stack = [start]

    while stack:
        lane = stack.pop()

        if lane in visited:
            continue

        visited.add(lane)
        result.append(lane)

        for next_lane in internal_graph.get(lane, []):
            if next_lane and next_lane.startswith(":"):
                stack.append(next_lane)

    return sorted(result)


emergency_movements = {
    "POLICE": [5],
    "AMBULANCE_2": [6, 7],
    "FIRE": [15],
    "AMBULANCE_1": [18],
}

print("\nB1 EMERGENCY INTERNAL PATH INSPECTION")
print("=" * 65)

for name, link_indices in emergency_movements.items():

    print(f"\n{name}")

    for link_index in link_indices:

        matches = [
            c for c in connections
            if c.get("tl") == "B1"
            and c.get("linkIndex") == str(link_index)
        ]

        for c in matches:
            via = c.get("via")

            print(
                f"Link {link_index}: "
                f"{c.get('from')} -> {c.get('to')}"
            )

            print("  Direction:", c.get("dir"))
            print("  First internal lane:", via)

            if via:
                print("  Complete internal path:", get_internal_path(via))

print("\nINSPECTION COMPLETE")