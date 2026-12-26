import xml.etree.ElementTree as ET

path = "simulation/network/fourway_emergency_test.net.xml"

root = ET.parse(path).getroot()

target_links = {5, 6, 7, 15, 18}

print("\nB1 TRAFFIC SIGNAL PHASES")
print("=" * 60)

tls = next(
    t for t in root.findall("tlLogic")
    if t.get("id") == "B1"
)

for index, phase in enumerate(tls.findall("phase")):
    state = phase.get("state")

    print(
        f"Phase {index} | "
        f"Duration: {phase.get('duration')} | "
        f"State: {state}"
    )

print("\nB1 CONTROLLED MOVEMENTS")
print("=" * 60)

for connection in root.findall("connection"):

    if connection.get("tl") != "B1":
        continue

    link = int(connection.get("linkIndex"))

    if link in target_links:

        print(
            f"Link: {link} | "
            f"From: {connection.get('from')} | "
            f"From lane: {connection.get('fromLane')} | "
            f"To: {connection.get('to')} | "
            f"To lane: {connection.get('toLane')} | "
            f"Via: {connection.get('via')} | "
            f"Direction: {connection.get('dir')}"
        )

print("\nINSPECTION COMPLETE")