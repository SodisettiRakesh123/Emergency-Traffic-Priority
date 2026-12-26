
"""
AI Emergency Green Corridor Controller
Stage 2.2: Runtime signal and occupancy audit.

SUMO simulation only.
Experimental B1-only controller.
Not for real-world traffic deployment.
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

    CONFLICT_LANES = {
        ":B1_1_0", ":B1_1_1",
        ":B1_3_0", ":B1_20_0",
        ":B1_4_0", ":B1_21_0",
        ":B1_6_0", ":B1_6_1",
        ":B1_11_0", ":B1_11_1",
        ":B1_13_0", ":B1_24_0",
    }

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

        self.audit_steps = 0
        self.conflict_checks = 0

        self.priority_state = (
            "r" * self.EMERGENCY_LINK
            + "G"
            + "r" * (
                self.SIGNAL_COUNT - self.EMERGENCY_LINK - 1
            )
        )

        self.failed = False

        print("\n====================================")
        print("B1 EMERGENCY PRIORITY CONTROLLER")
        print("STAGE 2.2 - RUNTIME AUDIT")
        print("====================================")

    def now(self):
        return traci.simulation.getTime()

    def set_state(self, new_state):

        self.state = new_state
        self.state_started = self.now()

        print(
            f"[{self.now():.1f}s] STATE: {self.state}"
        )

    def lane_occupancy(self, lanes):

        occupied = []

        for lane in lanes:

            vehicles = traci.lane.getLastStepVehicleIDs(lane)

            if vehicles:
                occupied.append((lane, vehicles))

        return occupied

    def audit_emergency_signal(self):

        actual = traci.trafficlight.getRedYellowGreenState(
            self.TLS_ID
        )

        if len(actual) != self.SIGNAL_COUNT:
            return False, "Unexpected signal-state length"

        for index, signal in enumerate(actual):

            if index == self.EMERGENCY_LINK:

                if signal != "G":
                    return False, (
                        f"Emergency link {index} is {signal}, expected G"
                    )

            elif signal != "r":

                return False, (
                    f"Link {index} is {signal}, expected r"
                )

        return True, actual

    def audit_conflict_occupancy(self):

        self.conflict_checks += 1

        occupied = self.lane_occupancy(
            self.CONFLICT_LANES
        )

        if occupied:
            return False, occupied

        return True, []

    def detect_emergency(self):

        for vehicle_id in traci.vehicle.getIDList():

            if (
                traci.vehicle.getTypeID(vehicle_id)
                not in self.EMERGENCY_TYPES
            ):
                continue

            for tls in traci.vehicle.getNextTLS(vehicle_id):

                if (
                    tls[0] == self.TLS_ID
                    and tls[1] == self.EMERGENCY_LINK
                    and 0 <= tls[2] <= self.DETECTION_DISTANCE
                ):
                    return vehicle_id

        return None

    def emergency_still_valid(self):

        if self.emergency_id not in traci.vehicle.getIDList():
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
            "y" if signal in ("G", "g") else "r"
            for signal in current
        )

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            yellow
        )

    def activate_emergency_green(self):

        if len(self.priority_state) != self.SIGNAL_COUNT:
            raise RuntimeError("Invalid priority signal length")

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            self.priority_state
        )

        valid, result = self.audit_emergency_signal()

        if not valid:
            self.fail_safe("Priority signal verification failed: " + result)
            return

        self.priority_started = self.now()

        self.set_state("EMERGENCY_GREEN")

        print("Emergency signal verified:", result)

    def emergency_path_occupied(self):

        return self.lane_occupancy(
            self.EMERGENCY_INTERNAL_LANES
        )

    def emergency_has_passed(self):

        if self.emergency_id not in traci.vehicle.getIDList():
            return False

        road = traci.vehicle.getRoadID(self.emergency_id)

        return road == "B1B2"

    def restore_original_program(self):

        occupied = self.emergency_path_occupied()

        if occupied:
            self.fail_safe(
                "Emergency internal path is still occupied"
            )
            return

        self.set_all_red()

        traci.trafficlight.setProgram(
            self.TLS_ID,
            self.original_program
        )

        traci.trafficlight.setPhase(
            self.TLS_ID,
            self.original_phase
        )

        self.emergency_id = None

        self.set_state("NORMAL")

        print("Original B1 program restored.")

    def fail_safe(self, reason):

        print("\nSAFETY AUDIT FAILURE:", reason)

        try:
            self.set_all_red()
        except traci.TraCIException:
            print("Unable to command all-red through TraCI.")

        self.failed = True
        self.set_state("FAILED")

    def initialize(self):

        controlled = traci.trafficlight.getControlledLinks(
            self.TLS_ID
        )

        if len(controlled) != self.SIGNAL_COUNT:
            raise RuntimeError("Unexpected B1 controlled-link count")

        existing_lanes = set(traci.lane.getIDList())

        required = (
            self.CONFLICT_LANES
            | self.EMERGENCY_INTERNAL_LANES
        )

        missing = required - existing_lanes

        if missing:
            raise RuntimeError(
                "Missing monitored lanes: " + str(sorted(missing))
            )

        self.original_program = (
            traci.trafficlight.getProgram(self.TLS_ID)
        )

        self.original_phase = (
            traci.trafficlight.getPhase(self.TLS_ID)
        )

        print("Original program:", self.original_program)
        print("Original phase:", self.original_phase)
        print("Controlled links:", len(controlled))
        print("Monitored conflict lanes:", len(self.CONFLICT_LANES))
        print("Monitored emergency lanes:",
              len(self.EMERGENCY_INTERNAL_LANES))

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

                    print("\nEMERGENCY DETECTED:", emergency)

                    self.set_yellow_for_current_greens()

                    self.set_state("YELLOW_TRANSITION")

            elif self.state == "YELLOW_TRANSITION":

                if now - self.state_started >= self.YELLOW_DURATION:

                    self.set_all_red()

                    self.set_state("ALL_RED_CLEARANCE")

            elif self.state == "ALL_RED_CLEARANCE":

                if now - self.state_started < self.ALL_RED_DURATION:
                    continue

                occupied = self.lane_occupancy(
                    self.CONFLICT_LANES
                )

                if occupied:
                    if now - self.state_started >= self.CLEARANCE_TIMEOUT:
                        self.fail_safe("Conflict lanes failed to clear")
                    continue

                if not self.emergency_still_valid():
                    self.fail_safe("Emergency approach is no longer valid")
                    continue

                self.activate_emergency_green()

            elif self.state == "EMERGENCY_GREEN":

                # Audit the signal on every simulation step.
                valid, result = self.audit_emergency_signal()

                self.audit_steps += 1

                if not valid:
                    self.fail_safe("Signal audit failed: " + result)
                    continue

                # Audit conflict lanes on every simulation step.
                clear, occupied = self.audit_conflict_occupancy()

                if not clear:
                    self.fail_safe(
                        "Conflict lane occupied during priority: "
                        + str(occupied)
                    )
                    continue

                if self.emergency_has_passed():

                    path_occupied = self.emergency_path_occupied()

                    if path_occupied:
                        continue

                    print("Emergency vehicle and internal path cleared.")

                    self.set_yellow_for_current_greens()

                    self.set_state("RECOVERY_YELLOW")

                elif now - self.priority_started >= self.PRIORITY_TIMEOUT:

                    self.fail_safe("Emergency priority timeout")

            elif self.state == "RECOVERY_YELLOW":

                if now - self.state_started >= self.YELLOW_DURATION:

                    self.set_all_red()

                    self.set_state("RECOVERY_ALL_RED")

            elif self.state == "RECOVERY_ALL_RED":

                if now - self.state_started >= self.ALL_RED_DURATION:

                    self.restore_original_program()

        print("\n====================================")
        print("STAGE 2.2 AUDIT REPORT")
        print("====================================")
        print("Final state:", self.state)
        print("Safety failure:", self.failed)
        print("Signal audit steps:", self.audit_steps)
        print("Conflict occupancy checks:", self.conflict_checks)

        if not self.failed and self.state == "NORMAL":
            print("Controller completed its test sequence.")
        else:
            print("Controller did not complete normal recovery.")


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
