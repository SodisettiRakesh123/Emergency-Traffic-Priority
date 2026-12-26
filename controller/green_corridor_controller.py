
"""
Experimental AI Emergency Green Corridor Controller
Stage 1: Emergency detection and B1 approach monitoring.

SUMO simulation only.
This version does NOT change traffic-light signals.
"""

import traci


class GreenCorridorController:

    def __init__(self, tls_id="B1"):

        self.tls_id = tls_id

        # Verified ambulance movement:
        # A1B1 -> B1B2
        self.emergency_link_index = 18

        self.conflicting_links = {
            1, 2, 3, 4, 6, 7, 11, 12, 13
        }

        self.detection_distance = 120.0

        self.state = "NORMAL"
        self.detected_vehicles = set()

        print("\n===================================")
        print("GREEN CORRIDOR CONTROLLER")
        print("===================================")
        print("Traffic light:", self.tls_id)
        print("Emergency link:", self.emergency_link_index)
        print("Detection distance:", self.detection_distance, "m")
        print("Mode: READ-ONLY")
        print("===================================\n")

    def get_state(self):
        return self.state

    def get_signal_state(self):
        return traci.trafficlight.getRedYellowGreenState(
            self.tls_id
        )

    def get_current_phase(self):
        return traci.trafficlight.getPhase(
            self.tls_id
        )

    def get_time(self):
        return traci.simulation.getTime()

    def detect_emergency_vehicle(self):

        detected = []

        for vehicle_id in traci.vehicle.getIDList():

            vehicle_type = traci.vehicle.getTypeID(
                vehicle_id
            )

            if vehicle_type not in (
                "ambulance",
                "fire",
                "police"
            ):
                continue

            next_tls = traci.vehicle.getNextTLS(
                vehicle_id
            )

            if not next_tls:
                continue

            for tls in next_tls:

                tls_id = tls[0]
                link_index = tls[1]
                distance = tls[2]
                signal = tls[3]

                if (
                    tls_id == self.tls_id
                    and link_index == self.emergency_link_index
                    and 0 <= distance <= self.detection_distance
                ):

                    detected.append({
                        "vehicle_id": vehicle_id,
                        "vehicle_type": vehicle_type,
                        "distance": distance,
                        "signal": signal,
                        "link_index": link_index
                    })

        return detected

    def monitor(self):

        print("Monitoring emergency vehicles...")
        print("Waiting for vehicles approaching B1.\n")

        while traci.simulation.getMinExpectedNumber() > 0:

            traci.simulationStep()

            vehicles = self.detect_emergency_vehicle()

            for vehicle in vehicles:

                vehicle_id = vehicle["vehicle_id"]

                if vehicle_id not in self.detected_vehicles:

                    self.detected_vehicles.add(vehicle_id)

                    print("\nEMERGENCY VEHICLE DETECTED")
                    print("--------------------------")
                    print("Simulation time:", self.get_time())
                    print("Vehicle ID:", vehicle_id)
                    print("Vehicle type:", vehicle["vehicle_type"])
                    print("Traffic light:", self.tls_id)
                    print("Signal link:", vehicle["link_index"])
                    print(
                        "Distance:",
                        round(vehicle["distance"], 2),
                        "m"
                    )
                    print("Current signal:", vehicle["signal"])
                    print(
                        "B1 phase:",
                        self.get_current_phase()
                    )
                    print(
                        "B1 signal state:",
                        self.get_signal_state()
                    )
                    print("Priority request: DETECTED")
                    print("Signal modification: DISABLED")

        print("\n===================================")
        print("SIMULATION COMPLETED")
        print("Vehicles detected:", len(self.detected_vehicles))
        print("Controller mode: READ-ONLY")
        print("===================================")


def main():

    config = (
        "simulation/config/"
        "green_corridor_emergency_test.sumocfg"
    )

    try:

        traci.start([
            "sumo",
            "-c",
            config,
            "--no-step-log",
            "true"
        ])

        controller = GreenCorridorController(
            tls_id="B1"
        )

        controller.monitor()

    except Exception as error:

        print("\nCONTROLLER ERROR:", error)
        raise

    finally:

        if traci.isLoaded():
            traci.close()


if __name__ == "__main__":
    main()
