
import csv
from pathlib import Path

import traci


CONFIG = "simulation/config/green_corridor.sumocfg"

OUTPUT_DIR = Path("results")
OUTPUT_FILE = OUTPUT_DIR / "green_corridor_baseline.csv"

EMERGENCY_VEHICLES = {
    "corridor_ambulance_1": "ambulance",
    "corridor_ambulance_2": "ambulance",
    "corridor_fire_1": "fire",
    "corridor_police_1": "police",
}


def evaluate_baseline():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    records = {}
    arrived = {}

    columns = [
        "vehicle_id",
        "vehicle_type",
        "departure_time",
        "arrival_time",
        "travel_time_seconds",
        "distance_m",
        "average_speed_kmh",
    ]

    traci.start(["sumo", "-c", CONFIG])

    try:

        while traci.simulation.getMinExpectedNumber() > 0:

            traci.simulationStep()

            current_time = traci.simulation.getTime()

            active = set(traci.vehicle.getIDList())

            for vehicle_id, vehicle_type in EMERGENCY_VEHICLES.items():

                if vehicle_id in active and vehicle_id not in records:

                    records[vehicle_id] = {
                        "vehicle_type": vehicle_type,
                        "departure_time": current_time,
                        "distance_m": 0.0,
                    }

                if vehicle_id in active and vehicle_id in records:

                    records[vehicle_id]["distance_m"] = (
                        traci.vehicle.getDistance(vehicle_id)
                    )

            for vehicle_id in traci.simulation.getArrivedIDList():

                if vehicle_id in records:
                    arrived[vehicle_id] = current_time

    finally:
        traci.close()

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()

        for vehicle_id, data in records.items():

            arrival_time = arrived.get(vehicle_id)

            if arrival_time is None:
                continue

            travel_time = (
                arrival_time - data["departure_time"]
            )

            distance = data["distance_m"]

            average_speed = (
                distance / travel_time * 3.6
                if travel_time > 0 else 0
            )

            writer.writerow({
                "vehicle_id": vehicle_id,
                "vehicle_type": data["vehicle_type"],
                "departure_time": data["departure_time"],
                "arrival_time": arrival_time,
                "travel_time_seconds": round(travel_time, 2),
                "distance_m": round(distance, 2),
                "average_speed_kmh": round(average_speed, 2),
            })

    print("\nBASELINE EVALUATION COMPLETED")
    print("Vehicles completed:", len(arrived))
    print("Output:", OUTPUT_FILE)

    for vehicle_id in EMERGENCY_VEHICLES:

        if vehicle_id in arrived:
            travel_time = (
                arrived[vehicle_id]
                - records[vehicle_id]["departure_time"]
            )

            print(
                vehicle_id,
                "| Travel time:",
                round(travel_time, 2),
                "seconds"
            )


if __name__ == "__main__":
    evaluate_baseline()
