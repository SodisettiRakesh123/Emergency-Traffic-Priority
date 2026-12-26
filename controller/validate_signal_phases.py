
import xml.etree.ElementTree as ET

NETWORK = "simulation/network/fourway.net.xml"

root = ET.parse(NETWORK).getroot()

for junction in root.findall("junction"):

    if junction.get("type") != "traffic_light":
        continue

    tls_id = junction.get("id")
    requests = junction.findall("request")

    connections = [
        c for c in root.findall("connection")
        if c.get("tl") == tls_id
    ]

    link_movements = {}

    for c in connections:
        link = int(c.get("linkIndex"))
        link_movements[link] = (
            c.get("from"),
            c.get("to"),
            c.get("dir")
        )

    traffic_light = next(
        t for t in root.findall("tlLogic")
        if t.get("id") == tls_id
    )

    print("\n" + "=" * 60)
    print("TRAFFIC LIGHT:", tls_id)
    print("=" * 60)

    for phase_number, phase in enumerate(
        traffic_light.findall("phase")
    ):

        state = phase.get("state")
        green_links = [
            i for i, char in enumerate(state)
            if char in ("G", "g")
        ]

        conflicts = []

        for i in green_links:

            if i >= len(requests):
                continue

            foes = requests[i].get("foes", "")

            for j in green_links:

                if i == j:
                    continue

                if j >= len(foes):
                    continue

                # SUMO request bit strings are displayed
                # from the highest index to the lowest.
                bit_position = len(foes) - 1 - j

                if foes[bit_position] == "1":
                    pair = tuple(sorted((i, j)))

                    if pair not in conflicts:
                        conflicts.append(pair)

        print(
            f"\nPhase {phase_number} | "
            f"Duration: {phase.get('duration')} | "
            f"State: {state}"
        )

        print("Green links:", green_links)

        if conflicts:
            print("POTENTIAL CONFLICTS:")

            for i, j in conflicts:
                print(
                    f"  Link {i}: {link_movements.get(i)}"
                )
                print(
                    f"  Link {j}: {link_movements.get(j)}"
                )
        else:
            print("No conflicts found in decoded request matrix.")
