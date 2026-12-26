import xml.etree.ElementTree as ET

path = "simulation/network/fourway_emergency_test.net.xml"
root = ET.parse(path).getroot()

junction = next(
    j for j in root.findall("junction")
    if j.get("id") == "B1"
)

requests = {
    int(r.get("index")): r
    for r in junction.findall("request")
}

connections = root.findall("connection")

link_connections = {
    int(c.get("linkIndex")): c
    for c in connections
    if c.get("tl") == "B1"
}

internal_graph = {}

for c in connections:

    source = c.get("from")
    target = c.get("to")

    if source and source.startswith(":"):
        internal_graph.setdefault(source, []).append(target)

emergency_links = {
    "POLICE": 5,
    "AMBULANCE_2_LANE_0": 6,
    "AMBULANCE_2_LANE_1": 7,
    "FIRE": 15,
    "AMBULANCE_1": 18,
}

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


print("\nB1 COMPLETE EMERGENCY CONFLICT PATHS")
print("=" * 65)

for name, emergency_link in emergency_links.items():

    request = requests[emergency_link]

    conflicts = [
    i for i, value in enumerate(reversed(request.get("foes", "")))
    if value == "1"
    ]

    print(f"\n{name} | Emergency link {emergency_link}")
    print("Conflicting request indices:", conflicts)

    all_lanes = set()

    for index in conflicts:

        connection = link_connections.get(index)

        if connection is None:
            print("Missing connection:", index)
            continue

        via = connection.get("via")

        if via:

            path_lanes = get_internal_path(via)
            all_lanes.update(path_lanes)

            print(
                f"  Request {index}: "
                f"{connection.get('from')} -> "
                f"{connection.get('to')} | "
                f"Internal path: {path_lanes}"
            )

    print("Combined conflict lanes:", sorted(all_lanes))

print("\nINSPECTION COMPLETE")