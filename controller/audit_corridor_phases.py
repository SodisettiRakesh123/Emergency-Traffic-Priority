
import xml.etree.ElementTree as ET

NETWORK = "simulation/network/fourway.net.xml"

CORRIDORS = {
    "CORRIDOR_1": [
        "A0A1", "A1B1", "B1B2", "B2C2"
    ],
    "CORRIDOR_2": [
        "C0C1", "C1B1", "B1A1", "A1A2"
    ],
    "CORRIDOR_3": [
        "A2A1", "A1B1", "B1B0", "B0C0"
    ],
    "CORRIDOR_4": [
        "C2C1", "C1B1", "B1B2", "B2A2"
    ],
}

root = ET.parse(NETWORK).getroot()

signals = {
    tls.get("id"): [
        phase.get("state")
        for phase in tls.findall("phase")
    ]
    for tls in root.findall("tlLogic")
}

connections = root.findall("connection")

print("\nEMERGENCY CORRIDOR SIGNAL AUDIT")

for corridor, edges in CORRIDORS.items():

    print("\n==========", corridor, "==========")

    for i in range(len(edges) - 1):

        incoming = edges[i]
        outgoing = edges[i + 1]

        matches = [
            c for c in connections
            if c.get("from") == incoming
            and c.get("to") == outgoing
            and c.get("tl") is not None
        ]

        if not matches:
            print(
                incoming, "->", outgoing,
                "| SIGNAL CONNECTION NOT FOUND"
            )
            continue

        for connection in matches:

            tls = connection.get("tl")
            link = int(connection.get("linkIndex"))

            print(
                "\nMovement:", incoming, "->", outgoing
            )
            print("Traffic light:", tls)
            print("Link index:", link)

            for phase_number, state in enumerate(signals[tls]):

                indication = state[link]

                print(
                    f"Phase {phase_number}: "
                    f"{indication}"
                )
