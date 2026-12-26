
import csv
import os
import time
from pathlib import Path

import traci

SUMO_CONFIG = "simulation/config/emergency.sumocfg"

OUTPUT_DIR = Path("results")
OUTPUT_FILE = OUTPUT_DIR / "gps_tracking.csv"

EMERGENCY_TYPES = {
    "ambulance",
    "fire",
    "police",
}

SIMULATION_DELAY = 0.1


def get_next_signal(vehicle_id):
    """Return the next traffic light and distance, if available."""

    next_tls = traci.vehicle.getNextTLS(vehicle_id)

    if not next_tls:
        return "", ""

    # TraCI tuple: (tlsID, tlsIndex, distance, state)
    tls_id, tls_index, distance, state = next_tls[0]

    return tls_id, round(distance, 2)


def track_emergency_vehicles():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    columns = [
        "simulation_time",
        "vehicle_id",
        "vehicle_type",
        "x",
        "y",
        "speed_mps",
        "speed_kmh",
        "heading_degrees",
        "current_road",
        "next_signal",
        "distance_to_signal_m",
        "route",
        "route_index",
    ]

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=columns
        )

        writer.writeheader()

        traci.start([
            "sumo-gui",
            "-c", SUMO_CONFIG
        ])

        print("\nGPS TRACKING STARTED")
        print("Monitoring emergency vehicles...")
        print("Output:", OUTPUT_FILE)

        try:
            while traci.simulation.getMinExpectedNumber() > 0:

                traci.simulationStep()

                simulation_time = traci.simulation.getTime()

                for vehicle_id in traci.vehicle.getIDList():

                    vehicle_type = traci.vehicle.getTypeID(
                        vehicle_id
                    )

                    if vehicle_type not in EMERGENCY_TYPES:
                        continue

                    x, y = traci.vehicle.getPosition(
                        vehicle_id
                    )

                    speed = traci.vehicle.getSpeed(
                        vehicle_id
                    )

                    heading = traci.vehicle.getAngle(
                        vehicle_id
                    )

                    current_road = traci.vehicle.getRoadID(
                        vehicle_id
                    )

                    next_signal, signal_distance = (
                        get_next_signal(vehicle_id)
                    )

                    route = traci.vehicle.getRoute(
                        vehicle_id
                    )

                    route_index = traci.vehicle.getRouteIndex(
                        vehicle_id
                    )

                    record = {
                        "simulation_time": simulation_time,
                        "vehicle_id": vehicle_id,
                        "vehicle_type": vehicle_type,
                        "x": round(x, 2),
                        "y": round(y, 2),
                        "speed_mps": round(speed, 2),
                        "speed_kmh": round(speed * 3.6, 2),
                        "heading_degrees": round(heading, 2),
                        "current_road": current_road,
                        "next_signal": next_signal,
                        "distance_to_signal_m": signal_distance,
                        "route": " ".join(route),
                        "route_index": route_index,
                    }

                    writer.writerow(record)

                    print(
                        f"GPS | {vehicle_id} | "
                        f"{vehicle_type} | "
                        f"X={x:.2f} Y={y:.2f} | "
                        f"Speed={speed * 3.6:.1f} km/h | "
                        f"Road={current_road} | "
                        f"Next TLS={next_signal}"
                    )

                csv_file.flush()
                time.sleep(SIMULATION_DELAY)

        finally:
            traci.close()
            print("\nGPS TRACKING FINISHED")
            print("CSV saved:", OUTPUT_FILE)


if __name__ == "__main__":
    track_emergency_vehicles()
