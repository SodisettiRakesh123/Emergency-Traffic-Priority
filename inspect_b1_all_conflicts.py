import xml.etree.ElementTree as ET

path = "simulation/network/fourway_emergency_test.net.xml"

root = ET.parse(path).getroot()

print("\nB1 COMPLETE CONTROLLED CONNECTION MAP")
print("=" * 75)

connections = [
    c for c in root.findall("connection")
    if c.get("tl") == "B1"
]

for c in sorted(connections, key=lambda x: int(x.get("linkIndex"))):

    print(
        f"Link {c.get('linkIndex'):>2} | "
        f"From {c.get('from'):>6} "
        f"lane {c.get('fromLane')} | "
        f"To {c.get('to'):>6} "
        f"lane {c.get('toLane')} | "
        f"Via {c.get('via')} | "
        f"Direction {c.get('dir')}"
    )

print("\nTOTAL CONTROLLED CONNECTIONS:", len(connections))
print("\nINSPECTION COMPLETE")