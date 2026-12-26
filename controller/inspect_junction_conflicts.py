
import xml.etree.ElementTree as ET

NETWORK = "simulation/network/fourway.net.xml"

root = ET.parse(NETWORK).getroot()

for junction_id in ["A1", "C1"]:

    junction = next(
        j for j in root.findall("junction")
        if j.get("id") == junction_id
    )

    connections = [
        c for c in root.findall("connection")
        if c.get("tl") == junction_id
    ]

    movements = {}

    for c in connections:
        link = int(c.get("linkIndex"))

        movements[link] = (
            c.get("from"),
            c.get("to"),
            c.get("dir")
        )

    requests = junction.findall("request")

    print("\n" + "=" * 65)
    print("JUNCTION:", junction_id)
    print("=" * 65)

    for i, request in enumerate(requests):

        foes = request.get("foes", "")
        conflicts = []

        for bit_position, bit in enumerate(foes):

            if bit == "1":
                # SUMO bit strings are ordered from
                # the highest index to the lowest index.
                other_index = len(foes) - 1 - bit_position

                if other_index in movements:
                    conflicts.append(
                        f"{other_index}:{movements[other_index]}"
                    )

        print("\nMovement index:", i)
        print("Movement:", movements.get(i, "NOT MAPPED"))
        print("Conflicting controlled movements:")

        if conflicts:
            for conflict in conflicts:
                print("  ", conflict)
        else:
            print("   None found among mapped controlled movements")
