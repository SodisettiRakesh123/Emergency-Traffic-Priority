
from pathlib import Path

import sumolib


NETWORK_FILE = Path("simulation/network/fourway.net.xml")


class EmergencyRoutePlanner:
    """Calculate emergency vehicle routes using the SUMO network."""

    def __init__(self, network_file=NETWORK_FILE):
        if not network_file.exists():
            raise FileNotFoundError(
                f"SUMO network not found: {network_file}"
            )

        self.net = sumolib.net.readNet(str(network_file))

        self.signalized_junctions = {
            tls.getID()
            for tls in self.net.getTrafficLights()
        }

        print("EMERGENCY ROUTE PLANNER INITIALIZED")
        print("Network:", network_file)
        print("Signalized junctions:", sorted(
            self.signalized_junctions
        ))

    def calculate_route(self, start_edge_id, destination_edge_id):

        try:
            start_edge = self.net.getEdge(start_edge_id)
            destination_edge = self.net.getEdge(
                destination_edge_id
            )

        except KeyError as exc:
            raise ValueError(
                f"Unknown network edge: {exc}"
            ) from exc

        result = self.net.getShortestPath(
            start_edge,
            destination_edge
        )

        edges, distance = result

        if not edges:
            raise ValueError(
                f"No route found from {start_edge_id} "
                f"to {destination_edge_id}"
            )

        edge_ids = [edge.getID() for edge in edges]

        intersections = []

        for edge in edges[:-1]:
            junction_id = edge.getToNode().getID()

            if junction_id in self.signalized_junctions:
                intersections.append(junction_id)

        return {
            "start_edge": start_edge_id,
            "destination_edge": destination_edge_id,
            "edges": edge_ids,
            "intersections": intersections,
            "distance_m": round(distance, 2),
            "intersection_count": len(intersections),
        }


def main():

    planner = EmergencyRoutePlanner()

    test_routes = [
        ("CORRIDOR_1", "A0A1", "B2C2"),
        ("CORRIDOR_2", "C0C1", "A1A2"),
        ("CORRIDOR_3", "A2A1", "B0C0"),
        ("CORRIDOR_4", "C2C1", "B2A2"),
    ]

    print("\n========== ROUTE CALCULATION RESULTS ==========")

    for name, start, destination in test_routes:

        route = planner.calculate_route(
            start,
            destination
        )

        print(f"\n{name}")
        print("Edges:", " -> ".join(route["edges"]))
        print(
            "Signalized intersections:",
            " -> ".join(route["intersections"])
        )
        print("Distance:", route["distance_m"], "meters")
        print(
            "Intersection count:",
            route["intersection_count"]
        )


if __name__ == "__main__":
    main()
