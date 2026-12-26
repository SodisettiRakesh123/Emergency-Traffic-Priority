
"""
AI Emergency Green Corridor Controller
STAGE 2.3 - MULTI-MOVEMENT QUEUE
Simultaneous emergency and mixed traffic test.

SUMO / TraCI experimental simulation only.
Not intended for real-world traffic deployment.
"""

import traci


class GreenCorridorController:

    TLS_ID = "B1"
    SIGNAL_COUNT = 20

    DETECTION_DISTANCE = 180.0

    YELLOW_DURATION = 3.0
    ALL_RED_DURATION = 2.0

    CLEARANCE_TIMEOUT = 20.0
    PRIORITY_TIMEOUT = 45.0

    EMERGENCY_TYPES = {
        "ambulance",
        "fire",
        "police",
    }

    MOVEMENTS = {

        5: {
            "name": "POLICE",
            "links": [5],
            "exit": "B1B2",
            "emergency_lanes": {
                ":B1_5_0"
            },
            "conflict_lanes": {
                ":B1_11_0",
                ":B1_11_1",
            },
        },

        6: {
            "name": "AMBULANCE_2",
            "links": [6, 7],
            "exit": "B1A1",
            "emergency_lanes": {
                ":B1_6_0",
                ":B1_6_1",
            },
            "conflict_lanes": {
                ":B1_0_0",
                ":B1_1_0",
                ":B1_1_1",
                ":B1_3_0",
                ":B1_11_0",
                ":B1_11_1",
                ":B1_13_0",
                ":B1_18_0",
                ":B1_19_0",
            },
        },

        7: {
            "name": "AMBULANCE_2",
            "links": [6, 7],
            "exit": "B1A1",
            "emergency_lanes": {
                ":B1_6_0",
                ":B1_6_1",
            },
            "conflict_lanes": {
                ":B1_0_0",
                ":B1_1_0",
                ":B1_1_1",
                ":B1_3_0",
                ":B1_11_0",
                ":B1_11_1",
                ":B1_13_0",
                ":B1_18_0",
                ":B1_19_0",
            },
        },

        15: {
            "name": "FIRE",
            "links": [15],
            "exit": "B1B0",
            "emergency_lanes": {
                ":B1_15_0"
            },
            "conflict_lanes": {
                ":B1_1_0",
                ":B1_1_1",
            },
        },

        18: {
            "name": "AMBULANCE_1",
            "links": [18],
            "exit": "B1B2",
            "emergency_lanes": {
                ":B1_18_0"
            },
            "conflict_lanes": {
                ":B1_1_0",
                ":B1_1_1",
                ":B1_3_0",
                ":B1_4_0",
                ":B1_6_0",
                ":B1_6_1",
                ":B1_11_0",
                ":B1_11_1",
                ":B1_13_0",
            },
        },
    }

    def __init__(self):

        self.state = "NORMAL"

        self.emergency_id = None
        self.active_movement = None
        self.active_link = None

        self.emergency_queue = []

        self.detected_emergencies = set()
        self.unsupported_logged = set()

        self.emergency_detection_times = {}
        self.emergency_wait_times = {}

        self.original_program = None
        self.original_phase = None

        self.state_started = 0.0
        self.priority_started = 0.0

        self.audit_steps = 0
        self.conflict_checks = 0

        self.completed_emergencies = []

        self.failed = False
        self.priority_state = None

        print("\n====================================")
        print("B1 EMERGENCY PRIORITY CONTROLLER")
        print("STAGE 2.3 - MULTI-MOVEMENT QUEUE")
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

            vehicles = traci.lane.getLastStepVehicleIDs(
                lane
            )

            if vehicles:
                occupied.append(
                    (lane, vehicles)
                )

        return occupied

    def build_priority_state(self, links):

        state = ["r"] * self.SIGNAL_COUNT

        for link in links:
            state[link] = "G"

        return "".join(state)

    def current_conflict_lanes(self):

        return self.MOVEMENTS[
            self.active_link
        ]["conflict_lanes"]

    def current_emergency_lanes(self):

        return self.MOVEMENTS[
            self.active_link
        ]["emergency_lanes"]

    def audit_emergency_signal(self):

        actual = (
            traci.trafficlight.getRedYellowGreenState(
                self.TLS_ID
            )
        )

        if actual != self.priority_state:

            return False, (
                f"Expected {self.priority_state}, "
                f"got {actual}"
            )

        return True, actual

    def audit_conflict_occupancy(self):

        self.conflict_checks += 1

        occupied = self.lane_occupancy(
            self.current_conflict_lanes()
        )

        if occupied:
            return False, occupied

        return True, []

    def collect_emergency_requests(self):

        vehicles = traci.vehicle.getIDList()

        for vehicle_id in vehicles:

            if vehicle_id in self.detected_emergencies:
                continue

            vehicle_type = traci.vehicle.getTypeID(
                vehicle_id
            )

            if vehicle_type not in self.EMERGENCY_TYPES:
                continue

            for tls in traci.vehicle.getNextTLS(
                vehicle_id
            ):

                if tls[0] != self.TLS_ID:
                    continue

                link_index = tls[1]
                distance = tls[2]

                if not (
                    0 <= distance <= self.DETECTION_DISTANCE
                ):
                    continue

                if link_index not in self.MOVEMENTS:

                    if vehicle_id not in self.unsupported_logged:

                        print(
                            f"[{self.now():.1f}s] "
                            f"UNSUPPORTED MOVEMENT: "
                            f"{vehicle_id} | "
                            f"Link {link_index}"
                        )

                        self.unsupported_logged.add(
                            vehicle_id
                        )

                    break

                movement = self.MOVEMENTS[
                    link_index
                ]

                request = {
                    "vehicle_id": vehicle_id,
                    "link": link_index,
                    "movement": movement["name"],
                    "detection_time": self.now(),
                }

                self.emergency_queue.append(
                    request
                )

                self.detected_emergencies.add(
                    vehicle_id
                )

                self.emergency_detection_times[
                    vehicle_id
                ] = self.now()

                print(
                    f"[{self.now():.1f}s] "
                    f"EMERGENCY QUEUED: "
                    f"{vehicle_id} | "
                    f"Movement: {movement['name']} | "
                    f"Link: {link_index} | "
                    f"Distance: {distance:.1f}m"
                )

                print(
                    "Queue length:",
                    len(self.emergency_queue)
                )

                break

    def emergency_still_valid(
        self,
        vehicle_id,
        movement
    ):

        if vehicle_id not in traci.vehicle.getIDList():
            return False

        for tls in traci.vehicle.getNextTLS(
            vehicle_id
        ):

            if (
                tls[0] == self.TLS_ID
                and tls[1] in movement["links"]
            ):
                return True

        return False

    def start_next_emergency(self):

        while self.emergency_queue:

            request = self.emergency_queue.pop(0)

            vehicle_id = request["vehicle_id"]
            link = request["link"]

            movement = self.MOVEMENTS[link]

            if not self.emergency_still_valid(
                vehicle_id,
                movement
            ):

                print(
                    f"[{self.now():.1f}s] "
                    f"QUEUED REQUEST EXPIRED: "
                    f"{vehicle_id}"
                )

                continue

            self.emergency_id = vehicle_id
            self.active_link = link
            self.active_movement = movement

            self.priority_state = (
                self.build_priority_state(
                    movement["links"]
                )
            )

            detected_at = request["detection_time"]

            wait_time = self.now() - detected_at

            self.emergency_wait_times[
                vehicle_id
            ] = wait_time

            print("\n====================================")
            print("EMERGENCY PRIORITY SELECTED")
            print("Vehicle:", vehicle_id)
            print("Movement:", movement["name"])
            print("Link:", link)
            print(
                f"Queue wait: {wait_time:.1f}s"
            )
            print(
                "Remaining queue:",
                len(self.emergency_queue)
            )
            print(
                "Priority state:",
                self.priority_state
            )
            print("====================================")

            self.set_yellow_for_current_greens()

            self.set_state(
                "YELLOW_TRANSITION"
            )

            return True

        self.emergency_id = None
        self.active_link = None
        self.active_movement = None

        return False

    def set_all_red(self):

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            "r" * self.SIGNAL_COUNT
        )

    def set_yellow_for_current_greens(self):

        current = (
            traci.trafficlight.getRedYellowGreenState(
                self.TLS_ID
            )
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

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            self.priority_state
        )

        valid, result = self.audit_emergency_signal()

        if not valid:

            self.fail_safe(
                "Priority signal verification failed: "
                + result
            )

            return

        self.priority_started = self.now()

        self.set_state(
            "EMERGENCY_GREEN"
        )

        print(
            "Emergency signal verified:",
            result
        )

        print(
            "Active emergency:",
            self.emergency_id
        )

    def emergency_has_passed(self):

        if (
            self.emergency_id
            not in traci.vehicle.getIDList()
        ):
            return False

        current_road = traci.vehicle.getRoadID(
            self.emergency_id
        )

        expected_exit = (
            self.active_movement["exit"]
        )

        return current_road == expected_exit

    def restore_original_program(self):

        occupied = self.lane_occupancy(
            self.current_emergency_lanes()
        )

        if occupied:

            self.fail_safe(
                "Emergency internal path is still occupied"
            )

            return

        completed_id = self.emergency_id

        self.set_all_red()

        traci.trafficlight.setProgram(
            self.TLS_ID,
            self.original_program
        )

        traci.trafficlight.setPhase(
            self.TLS_ID,
            self.original_phase
        )

        if completed_id:

            self.completed_emergencies.append(
                completed_id
            )

            print(
                "Completed emergency request:",
                completed_id
            )

        self.emergency_id = None
        self.active_link = None
        self.active_movement = None

        self.set_state("NORMAL")

        print(
            "Original B1 program restored."
        )

    def fail_safe(self, reason):

        print(
            "\nSAFETY AUDIT FAILURE:",
            reason
        )

        try:

            self.set_all_red()

        except traci.TraCIException:

            print(
                "Unable to command all-red through TraCI."
            )

        self.failed = True

        self.set_state("FAILED")

    def initialize(self):

        controlled = (
            traci.trafficlight.getControlledLinks(
                self.TLS_ID
            )
        )

        if len(controlled) != self.SIGNAL_COUNT:

            raise RuntimeError(
                "Unexpected B1 controlled-link count"
            )

        existing_lanes = set(
            traci.lane.getIDList()
        )

        required = set()

        for movement in self.MOVEMENTS.values():

            required.update(
                movement["conflict_lanes"]
            )

            required.update(
                movement["emergency_lanes"]
            )

        missing = required - existing_lanes

        if missing:

            raise RuntimeError(
                "Missing monitored lanes: "
                + str(sorted(missing))
            )

        self.original_program = (
            traci.trafficlight.getProgram(
                self.TLS_ID
            )
        )

        self.original_phase = (
            traci.trafficlight.getPhase(
                self.TLS_ID
            )
        )

        print(
            "Original program:",
            self.original_program
        )

        print(
            "Original phase:",
            self.original_phase
        )

        print(
            "Controlled links:",
            len(controlled)
        )

        print(
            "Supported movement groups:",
            4
        )

        print(
            "Unique monitored lanes:",
            len(required)
        )

    def run(self):

        self.initialize()

        while (
            traci.simulation.getMinExpectedNumber() > 0
            and not self.failed
        ):

            traci.simulationStep()

            now = self.now()

            # ==========================================
            # FIRE AND CAR1 BLOCKAGE DIAGNOSTIC
            # ==========================================

            if now >= 85 and now % 5 == 0:

                print("\n" + "=" * 65)
                print(
                    "[CONTROLLED SIMULATION VEHICLE DIAGNOSTIC]"
                )
                print("TIME:", now)
                print("=" * 65)

                for vehicle_id in (
                    "corridor_fire_1",
                    "car1"
                ):

                    print("\nVEHICLE:", vehicle_id)

                    if vehicle_id in traci.vehicle.getIDList():

                        lane_id = traci.vehicle.getLaneID(
                            vehicle_id
                        )

                        print(
                            "ROAD:",
                            traci.vehicle.getRoadID(
                                vehicle_id
                            )
                        )

                        print(
                            "LANE:",
                            lane_id
                        )

                        print(
                            "POSITION:",
                            traci.vehicle.getLanePosition(
                                vehicle_id
                            )
                        )

                        print(
                            "SPEED:",
                            traci.vehicle.getSpeed(
                                vehicle_id
                            )
                        )

                        print(
                            "NEXT TLS:",
                            traci.vehicle.getNextTLS(
                                vehicle_id
                            )
                        )

                        print(
                            "ROUTE:",
                            traci.vehicle.getRoute(
                                vehicle_id
                            )
                        )

                        print(
                            "WAITING TIME:",
                            traci.vehicle.getWaitingTime(
                                vehicle_id
                            )
                        )

                        print(
                            "VEHICLES ON THIS LANE:",
                            traci.lane.getLastStepVehicleIDs(
                                lane_id
                            )
                        )

                        print(
                            "LEADER:",
                            traci.vehicle.getLeader(
                                vehicle_id,
                                100
                            )
                        )

                    else:

                        print(
                            "VEHICLE NOT IN SIMULATION"
                        )

                print("\n" + "=" * 65)

            # ==========================================
            # EMERGENCY REQUEST COLLECTION
            # ==========================================

            self.collect_emergency_requests()

            # ==========================================
            # NORMAL STATE
            # ==========================================

            if self.state == "NORMAL":

                if self.emergency_id is None:

                    self.start_next_emergency()

            # ==========================================
            # YELLOW TRANSITION
            # ==========================================

            elif self.state == "YELLOW_TRANSITION":

                if (
                    now - self.state_started
                    >= self.YELLOW_DURATION
                ):

                    self.set_all_red()

                    self.set_state(
                        "ALL_RED_CLEARANCE"
                    )

            # ==========================================
            # ALL RED CLEARANCE
            # ==========================================

            elif self.state == "ALL_RED_CLEARANCE":

                if (
                    now - self.state_started
                    < self.ALL_RED_DURATION
                ):
                    continue

                occupied = self.lane_occupancy(
                    self.current_conflict_lanes()
                )

                if occupied:

                    if (
                        now - self.state_started
                        >= self.CLEARANCE_TIMEOUT
                    ):

                        self.fail_safe(
                            "Conflict lanes failed to clear"
                        )

                    continue

                if not self.emergency_still_valid(
                    self.emergency_id,
                    self.active_movement
                ):

                    self.fail_safe(
                        "Selected emergency approach "
                        "is no longer valid"
                    )

                    continue

                self.activate_emergency_green()

            # ==========================================
            # EMERGENCY GREEN
            # ==========================================

            elif self.state == "EMERGENCY_GREEN":

                valid, result = (
                    self.audit_emergency_signal()
                )

                self.audit_steps += 1

                if not valid:

                    self.fail_safe(
                        "Signal audit failed: "
                        + result
                    )

                    continue

                clear, occupied = (
                    self.audit_conflict_occupancy()
                )

                if not clear:

                    self.fail_safe(
                        "Conflict lane occupied "
                        "during priority: "
                        + str(occupied)
                    )

                    continue

                if self.emergency_has_passed():

                    occupied = self.lane_occupancy(
                        self.current_emergency_lanes()
                    )

                    if occupied:
                        continue

                    print(
                        "Emergency vehicle and "
                        "internal path cleared."
                    )

                    self.set_yellow_for_current_greens()

                    self.set_state(
                        "RECOVERY_YELLOW"
                    )

                elif (
                    now - self.priority_started
                    >= self.PRIORITY_TIMEOUT
                ):

                    self.fail_safe(
                        "Emergency priority timeout"
                    )

            # ==========================================
            # RECOVERY YELLOW
            # ==========================================

            elif self.state == "RECOVERY_YELLOW":

                if (
                    now - self.state_started
                    >= self.YELLOW_DURATION
                ):

                    self.set_all_red()

                    self.set_state(
                        "RECOVERY_ALL_RED"
                    )

            # ==========================================
            # RECOVERY ALL RED
            # ==========================================

            elif self.state == "RECOVERY_ALL_RED":

                if (
                    now - self.state_started
                    >= self.ALL_RED_DURATION
                ):

                    self.restore_original_program()

        self.print_report()

    def print_report(self):

        print("\n====================================")
        print("STAGE 2.3 MULTI-MOVEMENT AUDIT")
        print("====================================")

        print(
            "Final state:",
            self.state
        )

        print(
            "Safety failure:",
            self.failed
        )

        print(
            "Completed emergencies:",
            len(self.completed_emergencies)
        )

        for vehicle_id in self.completed_emergencies:

            wait = self.emergency_wait_times.get(
                vehicle_id,
                0.0
            )

            print(
                f"  {vehicle_id} | "
                f"Queue wait: {wait:.1f}s"
            )

        print(
            "Pending queue:",
            [
                item["vehicle_id"]
                for item in self.emergency_queue
            ]
        )

        print(
            "Signal audit steps:",
            self.audit_steps
        )

        print(
            "Conflict occupancy checks:",
            self.conflict_checks
        )

        print("====================================")


def main():

    config = (
        "simulation/config/"
        "green_corridor_simultaneous_traffic_test.sumocfg"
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
