
"""
AI Emergency Green Corridor Controller
Stage 2.1: B1-only experimental signal priority.

SUMO simulation only.
Not for real-world traffic signal deployment.
"""

import traci


class GreenCorridorController:

    TLS_ID = "B1"
    EMERGENCY_LINK = 18
    SIGNAL_COUNT = 20

    DETECTION_DISTANCE = 180.0

    YELLOW_DURATION = 3.0
    ALL_RED_DURATION = 2.0

    CLEARANCE_TIMEOUT = 20.0
    PRIORITY_TIMEOUT = 45.0

    EMERGENCY_TYPES = {"ambulance", "fire", "police"}

    # Complete internal paths of conflicting movements.
    CONFLICT_LANES = {
        ":B1_1_0",
        ":B1_1_1",
        ":B1_3_0",
        ":B1_20_0",
        ":B1_4_0",
        ":B1_21_0",
        ":B1_6_0",
        ":B1_6_1",
        ":B1_11_0",
        ":B1_11_1",
        ":B1_13_0",
        ":B1_24_0",
    }

    # Complete emergency internal path.
    EMERGENCY_INTERNAL_LANES = {
        ":B1_18_0",
        ":B1_26_0",
    }

    def __init__(self):

        self.state = "NORMAL"

        self.emergency_id = None

        self.original_program = None
        self.original_phase = None

        self.state_started = 0.0
        self.priority_started = 0.0

        self.priority_state = (
            "r" * self.EMERGENCY_LINK
            + "G"
            + "r" * (
                self.SIGNAL_COUNT
                - self.EMERGENCY_LINK
                - 1
            )
        )

        self.failed = False

        print("\n====================================")
        print("B1 EMERGENCY PRIORITY CONTROLLER")
        print("STAGE 2.1")
        print("====================================")
        print("Emergency link:", self.EMERGENCY_LINK)
        print("Conflict lanes:", len(self.CONFLICT_LANES))
        print("Emergency internal lanes:",
              len(self.EMERGENCY_INTERNAL_LANES))
        print("Mode: EXPERIMENTAL B1 ONLY")
        print("====================================\n")

    def now(self):
        return traci.simulation.getTime()

    def set_state(self, new_state):

        self.state = new_state
        self.state_started = self.now()

        print(
            f"[{self.now():.1f}s] "
            f"STATE: {self.state}"
        )

    def vehicles_on_lanes(self, lanes):

        occupied = []

        for lane in lanes:

            try:
                vehicles = traci.lane.getLastStepVehicleIDs(lane)

                if vehicles:
                    occupied.append((lane, vehicles))

            except traci.TraCIException:
                print("SAFETY ERROR: Cannot inspect lane:", lane)
                self.failed = True
                return None

        return occupied

    def occupied_conflict_lanes(self):

        return self.vehicles_on_lanes(self.CONFLICT_LANES)

    def detect_emergency(self):

        for vehicle_id in traci.vehicle.getIDList():

            vehicle_type = traci.vehicle.getTypeID(vehicle_id)

            if vehicle_type not in self.EMERGENCY_TYPES:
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

    def emergency_still_valid(self):

        if self.emergency_id not in traci.vehicle.getIDList():
            return False

        vehicle_type = traci.vehicle.getTypeID(
            self.emergency_id
        )

        if vehicle_type not in self.EMERGENCY_TYPES:
            return False

        for tls in traci.vehicle.getNextTLS(self.emergency_id):

            if (
                tls[0] == self.TLS_ID
                and tls[1] == self.EMERGENCY_LINK
            ):
                return True

        return False

    def set_all_red(self):

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            "r" * self.SIGNAL_COUNT
        )

    def set_yellow_for_current_greens(self):

        current = traci.trafficlight.getRedYellowGreenState(
            self.TLS_ID
        )

        yellow = "".join(
            "y" if value in ("G", "g") else "r"
            for value in current
        )

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            yellow
        )

    def activate_emergency_green(self):

        if len(self.priority_state) != self.SIGNAL_COUNT:
            raise RuntimeError("Invalid emergency signal length")

        if self.priority_state[self.EMERGENCY_LINK] != "G":
            raise RuntimeError("Emergency link is not protected green")

        for index, signal in enumerate(self.priority_state):

            if index != self.EMERGENCY_LINK and signal != "r":
                raise RuntimeError(
                    "Conflicting link is not red: " + str(index)
                )

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            self.priority_state
        )

        self.priority_started = self.now()

        self.set_state("EMERGENCY_GREEN")

        print("Protected emergency signal requested.")

    def emergency_path_occupied(self):

        return self.vehicles_on_lanes(
            self.EMERGENCY_INTERNAL_LANES
        )

    def emergency_has_passed(self):

        if self.emergency_id not in traci.vehicle.getIDList():
            return False

        road = traci.vehicle.getRoadID(self.emergency_id)

        lane = traci.vehicle.getLaneID(self.emergency_id)

        return (
            road == "B1B2"
            and lane not in self.EMERGENCY_INTERNAL_LANES
        )

    def restore_original_program(self):

        # Never restore normal traffic while emergency path is occupied.
        occupied = self.emergency_path_occupied()

        if occupied is None or occupied:
            print("RECOVERY BLOCKED: Emergency path not verified clear.")
            self.set_all_red()
            self.failed = True
            return

        # All-red is maintained before program restoration.
        self.set_all_red()

        traci.trafficlight.setProgram(
            self.TLS_ID,
            self.original_program
        )

        traci.trafficlight.setPhase(
            self.TLS_ID,
            self.original_phase
        )

        self.set_state("NORMAL")

        self.emergency_id = None

        print("Original B1 program restored.")

    def start_recovery(self):

        self.set_yellow_for_current_greens()

        self.set_state("RECOVERY_YELLOW")

    def fail_safe(self, reason):

        print("\nSAFETY ABORT:", reason)

        self.set_all_red()

        self.failed = True
        self.set_state("FAILED")

    def initialize(self):

        if traci.trafficlight.getControlledLinks(
            self.TLS_ID
        ) is None:
            raise RuntimeError("B1 controlled links unavailable")

        controlled = traci.trafficlight.getControlledLinks(
            self.TLS_ID
        )

        if len(controlled) != self.SIGNAL_COUNT:
            raise RuntimeError(
                "Expected 20 controlled links, found "
                + str(len(controlled))
            )

        self.original_program = (
            traci.trafficlight.getProgram(self.TLS_ID)
        )

        self.original_phase = (
            traci.trafficlight.getPhase(self.TLS_ID)
        )

        print("Original program:", self.original_program)
        print("Initial phase:", self.original_phase)

        print("Controlled links:", len(controlled))
        print("Priority state:", self.priority_state)

    def run(self):

        self.initialize()

        while (
            traci.simulation.getMinExpectedNumber() > 0
            and not self.failed
        ):

            traci.simulationStep()

            now = self.now()

            if self.state == "NORMAL":

                emergency = self.detect_emergency()

                if emergency:

                    self.emergency_id = emergency

                    print("\nEMERGENCY DETECTED")
                    print("Vehicle:", emergency)
                    print("Time:", now)

                    self.set_yellow_for_current_greens()

                    self.set_state("YELLOW_TRANSITION")

            elif self.state == "YELLOW_TRANSITION":

                if now - self.state_started >= self.YELLOW_DURATION:

                    self.set_all_red()
                    self.set_state("ALL_RED_CLEARANCE")

            elif self.state == "ALL_RED_CLEARANCE":

                if now - self.state_started < self.ALL_RED_DURATION:
                    continue

                occupied = self.occupied_conflict_lanes()

                if occupied is None:
                    self.fail_safe("Unable to inspect conflict lanes")
                    continue

                if occupied:

                    if now - self.state_started >= self.CLEARANCE_TIMEOUT:
                        self.fail_safe(
                            "Conflicting internal lanes did not clear"
                        )

                    continue

                if not self.emergency_still_valid():

                    self.fail_safe(
                        "Emergency vehicle or approach no longer valid"
                    )

                    continue

                self.activate_emergency_green()

            elif self.state == "EMERGENCY_GREEN":

                if self.emergency_has_passed():

                    print("Emergency vehicle passed B1.")

                    self.start_recovery()

                elif (
                    now - self.priority_started
                    >= self.PRIORITY_TIMEOUT
                ):

                    self.fail_safe(
                        "Emergency priority timeout"
                    )

            elif self.state == "RECOVERY_YELLOW":

                if now - self.state_started >= self.YELLOW_DURATION:

                    self.set_all_red()
                    self.set_state("RECOVERY_ALL_RED")

            elif self.state == "RECOVERY_ALL_RED":

                if now - self.state_started >= self.ALL_RED_DURATION:

                    self.restore_original_program()

        print("\n====================================")
        print("STAGE 2.1 SIMULATION FINISHED")
        print("Final controller state:", self.state)
        print("Safety failure:", self.failed)
        print("====================================")

        if self.failed:
            print("B1 remains in fail-safe state until simulation closes.")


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
