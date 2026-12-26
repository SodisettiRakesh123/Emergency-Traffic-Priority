
"""
AI Emergency Green Corridor Controller
Stage 2: B1 emergency signal priority.

SUMO simulation only.
Controls B1 only.
Uses verified emergency vehicle type and route movement.
"""

import traci


class GreenCorridorController:

    TLS_ID = "B1"
    EMERGENCY_LINK = 18

    DETECTION_DISTANCE = 120.0
    YELLOW_DURATION = 3.0
    ALL_RED_DURATION = 2.0
    CLEARANCE_TIMEOUT = 20.0
    PRIORITY_TIMEOUT = 45.0

    CONFLICT_LANES = {
        ":B1_1_0",
        ":B1_1_1",
        ":B1_20_0",
        ":B1_21_0",
        ":B1_6_0",
        ":B1_6_1",
        ":B1_11_0",
        ":B1_11_1",
        ":B1_24_0",
    }

    def __init__(self):

        self.state = "NORMAL"
        self.emergency_id = None
        self.original_program = None
        self.original_phase = None
        self.priority_start = None

        self.priority_state = (
            "r" * self.EMERGENCY_LINK
            + "G"
            + "r" * (20 - self.EMERGENCY_LINK - 1)
        )

        print("\n====================================")
        print("B1 EMERGENCY PRIORITY CONTROLLER")
        print("Stage 2")
        print("====================================")
        print("Emergency link:", self.EMERGENCY_LINK)
        print("Conflict lanes:", len(self.CONFLICT_LANES))
        print("Mode: B1 ONLY")
        print("====================================\n")

    def now(self):
        return traci.simulation.getTime()

    def occupied_conflict_lanes(self):

        occupied = []

        for lane in self.CONFLICT_LANES:

            if traci.lane.getLastStepVehicleNumber(lane) > 0:
                occupied.append(lane)

        return occupied

    def detect_emergency(self):

        for vehicle_id in traci.vehicle.getIDList():

            vehicle_type = traci.vehicle.getTypeID(vehicle_id)

            if vehicle_type not in ("ambulance", "fire", "police"):
                continue

            for tls in traci.vehicle.getNextTLS(vehicle_id):

                tls_id, link, distance, signal = tls

                if (
                    tls_id == self.TLS_ID
                    and link == self.EMERGENCY_LINK
                    and 0 <= distance <= self.DETECTION_DISTANCE
                ):
                    return vehicle_id

        return None

    def set_all_red(self):

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            "r" * 20
        )

    def yellow_transition(self):

        current = traci.trafficlight.getRedYellowGreenState(
            self.TLS_ID
        )

        yellow = "".join(
            "y" if signal in ("G", "g") else "r"
            for signal in current
        )

        print("State: YELLOW_TRANSITION")
        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            yellow
        )

        start = self.now()

        while self.now() - start < self.YELLOW_DURATION:
            traci.simulationStep()

    def all_red_clearance(self):

        print("State: ALL_RED_CLEARANCE")

        self.set_all_red()

        start = self.now()

        while self.now() - start < self.ALL_RED_DURATION:
            traci.simulationStep()

        clearance_start = self.now()

        while True:

            occupied = self.occupied_conflict_lanes()

            if not occupied:
                print("Conflict lanes clear.")
                return True

            if self.now() - clearance_start >= self.CLEARANCE_TIMEOUT:

                print("SAFETY ABORT: Conflict lanes did not clear.")
                print("Occupied lanes:", occupied)

                return False

            traci.simulationStep()

    def emergency_green(self):

        print("State: EMERGENCY_GREEN")
        print("Emergency vehicle:", self.emergency_id)

        self.priority_start = self.now()

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            self.priority_state
        )

        print("Protected B1 emergency green activated.")

    def emergency_has_passed(self):

        if self.emergency_id not in traci.vehicle.getIDList():
            return True

        road = traci.vehicle.getRoadID(self.emergency_id)

        # Verified ambulance movement exits B1 onto B1B2.
        return road == "B1B2"

    def recover(self):

        print("State: RECOVERY")

        # Restore the original static signal program.
        traci.trafficlight.setProgram(
            self.TLS_ID,
            self.original_program
        )

        traci.trafficlight.setPhase(
            self.TLS_ID,
            self.original_phase
        )

        self.state = "NORMAL"
        self.emergency_id = None

        print("Original B1 signal program restored.")

    def run(self):

        self.original_program = (
            traci.trafficlight.getProgram(self.TLS_ID)
        )

        self.original_phase = (
            traci.trafficlight.getPhase(self.TLS_ID)
        )

        print("Original program:", self.original_program)
        print("Initial phase:", self.original_phase)

        while traci.simulation.getMinExpectedNumber() > 0:

            traci.simulationStep()

            if self.state == "NORMAL":

                emergency = self.detect_emergency()

                if emergency:

                    self.emergency_id = emergency
                    self.state = "EMERGENCY_DETECTED"

                    print("\nEMERGENCY DETECTED")
                    print("Vehicle:", emergency)
                    print("Time:", self.now())

                    self.yellow_transition()

                    self.state = "ALL_RED_CLEARANCE"

                    if not self.all_red_clearance():

                        # Fail safe: do not grant emergency green.
                        print("B1 remains ALL RED for safety.")
                        return

                    # Ensure the emergency vehicle still exists
                    # and still approaches the intended movement.
                    if emergency not in traci.vehicle.getIDList():
                        self.recover()
                        continue

                    valid = any(
                        tls[0] == self.TLS_ID
                        and tls[1] == self.EMERGENCY_LINK
                        for tls in traci.vehicle.getNextTLS(emergency)
                    )

                    if not valid:
                        self.recover()
                        continue

                    self.emergency_green()
                    self.state = "EMERGENCY_GREEN"

            elif self.state == "EMERGENCY_GREEN":

                if self.emergency_has_passed():

                    print("Emergency vehicle passed B1.")
                    self.recover()

                elif (
                    self.now() - self.priority_start
                    >= self.PRIORITY_TIMEOUT
                ):

                    print("PRIORITY TIMEOUT.")
                    print("B1 remains ALL RED for safety.")
                    self.set_all_red()
                    return

        print("\nSimulation completed.")

        if self.state == "NORMAL":
            print("B1 controller finished normally.")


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

        controller = GreenCorridorController()
        controller.run()

    finally:

        if traci.isLoaded():
            traci.close()


if __name__ == "__main__":
    main()
