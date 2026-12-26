
import traci
import heapq
import itertools
import time

SUMO_CONFIG = "simulation/config/emergency.sumocfg"

PRIORITY = {
    "ambulance": 1,
    "fire": 2,
    "police": 3
}

APPROACH_PHASE = {
    "B2B1": 0,
    "B0B1": 0,
    "C1B1": 2,
    "A1B1": 2
}

TLS_ID = "B1"
DETECTION_DISTANCE = 120
YELLOW_DURATION = 3
SIMULATION_DELAY = 0.1

queue = []
counter = itertools.count()
registered = set()
active_vehicle = None


def get_emergency_type(vehicle_id):
    type_id = traci.vehicle.getTypeID(vehicle_id)
    return type_id if type_id in PRIORITY else None


def detect_emergency_vehicles():

    for vehicle_id in traci.vehicle.getIDList():

        if vehicle_id in registered:
            continue

        vehicle_type = get_emergency_type(vehicle_id)

        if vehicle_type is None:
            continue

        road = traci.vehicle.getRoadID(vehicle_id)

        if road not in APPROACH_PHASE:
            continue

        lane_id = traci.vehicle.getLaneID(vehicle_id)

        distance = (
            traci.lane.getLength(lane_id)
            - traci.vehicle.getLanePosition(vehicle_id)
        )

        if 0 <= distance <= DETECTION_DISTANCE:

            arrival_order = next(counter)

            heapq.heappush(
                queue,
                (
                    PRIORITY[vehicle_type],
                    arrival_order,
                    vehicle_id,
                    road,
                    APPROACH_PHASE[road]
                )
            )

            registered.add(vehicle_id)

            print(
                f"DETECTED: {vehicle_id} | "
                f"TYPE: {vehicle_type} | "
                f"ROAD: {road} | "
                f"DISTANCE: {distance:.1f}m"
            )


def select_next_vehicle():

    while queue:

        selected = heapq.heappop(queue)
        vehicle_id = selected[2]

        if vehicle_id in traci.vehicle.getIDList():
            return selected

    return None


def release_active_vehicle():

    global active_vehicle

    if active_vehicle is not None:
        print(
            "RELEASED AFTER CROSSING B1:",
            active_vehicle["id"]
        )

    active_vehicle = None


def vehicle_crossed_junction():

    if active_vehicle is None:
        return False

    vehicle_id = active_vehicle["id"]
    incoming_road = active_vehicle["incoming_road"]

    if vehicle_id not in traci.vehicle.getIDList():
        return True

    current_road = traci.vehicle.getRoadID(vehicle_id)

    # Internal junction roads begin with ":"
    # Wait until the vehicle reaches an outgoing road.
    if current_road.startswith(":"):
        return False

    return current_road != incoming_road


def run():

    global active_vehicle

    traci.start([
        "sumo-gui",
        "-c", SUMO_CONFIG
    ])

    print("\nEMERGENCY TRAFFIC CONTROLLER STARTED")
    print("Monitoring central junction:", TLS_ID)

    switching = False
    switch_start = 0
    pending_phase = None

    try:

        while traci.simulation.getMinExpectedNumber() > 0:

            traci.simulationStep()
            time.sleep(SIMULATION_DELAY)

            detect_emergency_vehicles()

            current_time = traci.simulation.getTime()

            # Complete yellow clearance
            if switching:

                if current_time - switch_start >= YELLOW_DURATION:

                    traci.trafficlight.setPhase(
                        TLS_ID,
                        pending_phase
                    )

                    print(
                        "EMERGENCY GREEN ACTIVATED:",
                        pending_phase
                    )

                    switching = False

                continue

            # Check whether the active emergency vehicle
            # has crossed the central junction.
            if active_vehicle is not None:

                if vehicle_crossed_junction():
                    release_active_vehicle()

            # Select the next highest-priority vehicle
            if active_vehicle is None:

                selected = select_next_vehicle()

                if selected:

                    priority, order, vehicle_id, incoming_road, target_phase = selected

                    active_vehicle = {
                        "id": vehicle_id,
                        "incoming_road": incoming_road,
                        "target_phase": target_phase
                    }

                    print(
                        "\nSELECTED:",
                        vehicle_id,
                        "| PRIORITY:",
                        priority,
                        "| FIFO:",
                        order
                    )

            if active_vehicle is None:
                continue

            vehicle_id = active_vehicle["id"]
            target_phase = active_vehicle["target_phase"]

            if vehicle_id not in traci.vehicle.getIDList():
                release_active_vehicle()
                continue

            current_phase = traci.trafficlight.getPhase(TLS_ID)

            if current_phase == target_phase:
                continue

            if current_phase == 0 and target_phase == 2:

                traci.trafficlight.setPhase(TLS_ID, 1)

                switching = True
                switch_start = current_time
                pending_phase = 2

            elif current_phase == 2 and target_phase == 0:

                traci.trafficlight.setPhase(TLS_ID, 3)

                switching = True
                switch_start = current_time
                pending_phase = 0

    finally:

        traci.close()
        print("\nSIMULATION FINISHED")


if __name__ == "__main__":
    run()
