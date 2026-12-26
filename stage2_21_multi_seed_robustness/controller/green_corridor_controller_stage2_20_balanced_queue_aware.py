"""
AI Emergency Green Corridor Controller
STAGE 2.20 - BALANCED QUEUE-AWARE OPTIMIZATION

Supports:
- Multiple emergency requests and priority queue.
- Ambulance, fire and police movements.
- Variable emergency vehicle speeds configured in SUMO.
- Dynamic blocker detection for supported emergency approaches.
- Blocker-only green signal (one controlled link at a time).
- Dynamic conflict-lane discovery using SUMO getFoes().
- Yellow and all-red transitions.
- Emergency and blocker signal audits.
- Conflict occupancy audits.
- Emergency recovery and original signal restoration.
- Adaptive request batching before priority selection.
- Normal traffic queue monitoring.
- Queue-persistence-based adaptive green timing.
- Rolling queue history and exponential smoothing.
- Halted and approaching vehicle demand measurement.
- Bounded green-time adjustments.
- Emergency-safe restoration of normal signal timing.

SUMO / TraCI experimental simulation only.
Not intended for real-world traffic deployment.
"""

import traci
import sys
class GreenCorridorController:

    TLS_ID = "B1"
    SIGNAL_COUNT = 20

    DETECTION_DISTANCE = 180.0

    YELLOW_DURATION = 3.0
    ALL_RED_DURATION = 2.0

    # ==========================================
    # STAGE 2.20 BALANCED QUEUE-AWARE ADAPTIVE TIMING
    # ==========================================

    MIN_NORMAL_GREEN = 35.0
    MAX_NORMAL_GREEN = 60.0

    BASE_NORMAL_GREEN = {
        0: 42.0,
        2: 52.0,
    }

    MIN_GREEN_HOLD_DURATION = 10.0
    DEMAND_RECHECK_INTERVAL = 10.0
    APPROACH_DETECTION_DISTANCE = 100.0

    HALTED_CAR_WEIGHT = 2.0
    APPROACHING_CAR_WEIGHT = 1.0

    MAX_GREEN_CHANGE_PER_UPDATE = 2.0

    # Queue persistence configuration.
    QUEUE_HISTORY_WINDOW = 6
    QUEUE_PERSISTENCE_WEIGHT = 0.2
    QUEUE_PRESSURE_DECAY = 0.5
    MAX_QUEUE_PERSISTENCE_SCORE = 8.0

    NORTH_SOUTH_LANES = (
        "B0B1_0",
        "B0B1_1",
        "B2B1_0",
        "B2B1_1",
    )

    EAST_WEST_LANES = (
        "A1B1_0",
        "A1B1_1",
        "C1B1_0",
        "C1B1_1",
    )

    CLEARANCE_TIMEOUT = 20.0
    PRIORITY_TIMEOUT = 45.0

    REQUEST_BATCH_WINDOW = 2.0
    MIN_REQUEST_BATCH_WINDOW = 0.5
    MAX_REQUEST_BATCH_WINDOW = 2.0
    BATCH_ETA_FACTOR = 0.025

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
        self.request_batch_started = None

        self.detected_emergencies = set()
        self.unsupported_logged = set()

        self.emergency_detection_times = {}
        self.emergency_wait_times = {}

        self.original_program = None
        self.original_phase = None
        self.saved_normal_phase = None
        self.saved_normal_remaining = None

        self.state_started = 0.0
        self.priority_started = 0.0

        self.audit_steps = 0
        self.conflict_checks = 0

        # Normal traffic queue monitoring.
        self.queue_monitor_lanes = [
            "A1B1_0", "A1B1_1",
            "B0B1_0", "B0B1_1",
            "B2B1_0", "B2B1_1",
            "C1B1_0", "C1B1_1",
        ]

        # (simulation_time, state, lane_id, halted_car_count)
        self.queue_samples = []

        # Stage 2.20 rolling queue history.
        self.queue_history = {
            lane: []
            for lane in self.queue_monitor_lanes
        }

        # Smoothed persistence score for each approach lane.
        self.queue_persistence_scores = {
            lane: 0.0
            for lane in self.queue_monitor_lanes
        }

        # Adaptive timing records:
        # (time, phase, own_halted, own_approaching,
        #  opposing_halted, opposing_approaching,
        #  own_persistence, opposing_persistence,
        #  own_pressure, opposing_pressure, target_green)
        self.adaptive_timing_records = []

        self.adaptive_phase = None
        self.adaptive_phase_started = None
        self.adaptive_phase_target_duration = None
        self.last_adaptive_update = -1e9

        # A restored phase is allowed to finish its saved remaining
        # time without being immediately extended by adaptive timing.
        self.adaptive_phase_locked = False

        self.completed_emergencies = []

        self.failed = False
        self.priority_state = None

        # Dynamic blocker information.
        self.blocker_id = None
        self.blocker_link = None
        self.blocker_lane = None
        self.blocker_road = None
        self.blocker_movement = None
        self.blocker_state = None

        self.blocker_clearing_started = 0.0

        # Diagnostic measurements.
        self.emergency_service_started = None
        self.emergency_green_started = None
        self.recovery_started = None

        self.blocker_duration_records = []
        self.emergency_green_records = []
        self.recovery_duration_records = []
        self.service_duration_records = []

        print("\n====================================")
        print("B1 EMERGENCY PRIORITY CONTROLLER")
        print("STAGE 2.20 - BALANCED QUEUE-AWARE OPTIMIZATION")
        print("====================================")

    # ==========================================
    # BASIC METHODS
    # ==========================================

    def now(self):
        return traci.simulation.getTime()

    def adaptive_batch_window(self):

        if not self.emergency_queue:
            return self.MAX_REQUEST_BATCH_WINDOW

        windows = []

        for request in self.emergency_queue:

            distance = max(
                0.0,
                float(
                    request.get(
                        "distance",
                        self.DETECTION_DISTANCE
                    )
                )
            )

            speed = max(
                1.0,
                float(request.get("speed", 0.0))
            )

            eta = distance / speed
            window = eta * self.BATCH_ETA_FACTOR

            window = max(
                self.MIN_REQUEST_BATCH_WINDOW,
                min(self.MAX_REQUEST_BATCH_WINDOW, window)
            )

            windows.append(window)

        return min(windows)

    def set_state(self, new_state):

        self.state = new_state
        self.state_started = self.now()

        print(
            f"[{self.now():.1f}s] STATE: {self.state}"
        )

    # ==========================================
    # NORMAL TRAFFIC QUEUE MONITORING
    # ==========================================

    def sample_normal_traffic_queues(self, now):

        current_state = self.state

        for lane in self.queue_monitor_lanes:

            try:
                vehicle_ids = (
                    traci.lane.getLastStepVehicleIDs(lane)
                )
            except traci.TraCIException:
                continue

            halted_cars = 0

            for vehicle_id in vehicle_ids:

                try:

                    vehicle_type = (
                        traci.vehicle.getTypeID(vehicle_id)
                    )

                    if vehicle_type != "car":
                        continue

                    vehicle_speed = (
                        traci.vehicle.getSpeed(vehicle_id)
                    )

                    if vehicle_speed <= 0.1:
                        halted_cars += 1

                except traci.TraCIException:
                    continue

            # Keep the existing raw queue measurements.
            self.queue_samples.append(
                (
                    now,
                    current_state,
                    lane,
                    halted_cars
                )
            )

            # Stage 2.20: update rolling history.
            history = self.queue_history[lane]

            history.append(halted_cars)

            if len(history) > self.QUEUE_HISTORY_WINDOW:
                history.pop(0)

            # Calculate the mean queue count in the rolling window.
            rolling_average = (
                sum(history) / len(history)
                if history
                else 0.0
            )

            # Exponential smoothing:
            # New observations influence the score while older
            # queue observations gradually lose influence.
            previous_score = (
                self.queue_persistence_scores[lane]
            )

            decay = self.QUEUE_PRESSURE_DECAY

            smoothed_score = (
                decay * previous_score
                + (1.0 - decay) * rolling_average
            )

            smoothed_score = max(
                0.0,
                min(
                    self.MAX_QUEUE_PERSISTENCE_SCORE,
                    smoothed_score
                )
            )

            self.queue_persistence_scores[lane] = (
                smoothed_score
            )

    def print_queue_monitor_report(self):

        print("\n====================================")
        print("STAGE 2.20 BALANCED QUEUE-AWARE TRAFFIC MONITOR")
        print("====================================")

        print(
            "Total queue samples:",
            len(self.queue_samples)
        )

        if not self.queue_samples:
            print("No queue samples were collected.")
            return

        states = sorted({
            sample[1]
            for sample in self.queue_samples
        })

        for state in states:

            print(f"\nController state: {state}")

            for lane in self.queue_monitor_lanes:

                values = [
                    sample[3]
                    for sample in self.queue_samples
                    if (
                        sample[1] == state
                        and sample[2] == lane
                    )
                ]

                if not values:
                    continue

                print(
                    f"{lane}: "
                    f"average halted cars="
                    f"{sum(values) / len(values):.2f}, "
                    f"maximum halted cars={max(values)}, "
                    f"samples={len(values)}"
                )

        print("\nOVERALL LANE QUEUE MEASUREMENTS")

        for lane in self.queue_monitor_lanes:

            values = [
                sample[3]
                for sample in self.queue_samples
                if sample[2] == lane
            ]

            if values:

                print(
                    f"{lane}: "
                    f"average halted cars="
                    f"{sum(values) / len(values):.2f}, "
                    f"maximum halted cars={max(values)}, "
                    f"persistence score="
                    f"{self.queue_persistence_scores[lane]:.2f}"
                )

        print("====================================")

    # ==========================================
    # NORMAL TRAFFIC DEMAND MEASUREMENT
    # ==========================================

    def count_normal_traffic_demand(self, lanes):

        halted = 0
        approaching = 0

        for lane in lanes:

            try:
                vehicle_ids = (
                    traci.lane.getLastStepVehicleIDs(lane)
                )
            except traci.TraCIException:
                continue

            for vehicle_id in vehicle_ids:

                try:

                    if (
                        traci.vehicle.getTypeID(vehicle_id)
                        != "car"
                    ):
                        continue

                    speed = traci.vehicle.getSpeed(vehicle_id)

                    if speed <= 0.1:
                        halted += 1
                        continue

                    next_tls = traci.vehicle.getNextTLS(
                        vehicle_id
                    )

                    approaching_b1 = False

                    for tls in next_tls:

                        if (
                            tls[0] == self.TLS_ID
                            and 0.0 <= float(tls[2])
                            <= self.APPROACH_DETECTION_DISTANCE
                        ):
                            approaching_b1 = True
                            break

                    if approaching_b1:
                        approaching += 1

                except traci.TraCIException:
                    continue

        return halted, approaching

    # ==========================================
    # STAGE 2.20 QUEUE PERSISTENCE CALCULATION
    # ==========================================

    def calculate_queue_persistence(self, lanes):

        return sum(
            self.queue_persistence_scores.get(lane, 0.0)
            for lane in lanes
        )

    # ==========================================
    # STAGE 2.20 BALANCED ADAPTIVE TIMING
    # ==========================================

    def reset_adaptive_phase_tracking(self, phase, now):

        self.adaptive_phase = phase
        self.adaptive_phase_started = now

        self.adaptive_phase_target_duration = (
            self.BASE_NORMAL_GREEN[phase]
        )

        self.last_adaptive_update = -1e9
        self.adaptive_phase_locked = False

    def apply_adaptive_normal_timing(self):

        if self.state != "NORMAL":
            return

        if self.emergency_id is not None:
            return

        if self.emergency_queue:
            return

        phase = traci.trafficlight.getPhase(self.TLS_ID)
        now = self.now()

        # Only adapt the two normal green phases.
        if phase not in self.BASE_NORMAL_GREEN:
            return

        # Detect a new green phase.
        if phase != self.adaptive_phase:

            self.reset_adaptive_phase_tracking(
                phase,
                now
            )

        # Do not alter a phase whose remaining time was restored
        # after emergency service.
        if self.adaptive_phase_locked:
            return

        if self.adaptive_phase_started is None:

            self.reset_adaptive_phase_tracking(
                phase,
                now
            )

        # Protect the initial green period from premature adjustment.
        if (
            now - self.adaptive_phase_started
            < self.MIN_GREEN_HOLD_DURATION
        ):
            return

        if (
            now - self.last_adaptive_update
            < self.DEMAND_RECHECK_INTERVAL
        ):
            return

        if phase == 0:

            own_lanes = self.NORTH_SOUTH_LANES
            opposing_lanes = self.EAST_WEST_LANES

        else:

            own_lanes = self.EAST_WEST_LANES
            opposing_lanes = self.NORTH_SOUTH_LANES

        own_halted, own_approaching = (
            self.count_normal_traffic_demand(own_lanes)
        )

        opposing_halted, opposing_approaching = (
            self.count_normal_traffic_demand(opposing_lanes)
        )

        # Persistent queue pressure for both directions.
        own_persistence = (
            self.calculate_queue_persistence(own_lanes)
        )

        opposing_persistence = (
            self.calculate_queue_persistence(opposing_lanes)
        )

        # Current traffic demand.
        own_current_demand = (
            own_halted * self.HALTED_CAR_WEIGHT
            + own_approaching * self.APPROACHING_CAR_WEIGHT
        )

        opposing_current_demand = (
            opposing_halted * self.HALTED_CAR_WEIGHT
            + opposing_approaching * self.APPROACHING_CAR_WEIGHT
        )

        # Combined current demand and queue persistence.
        own_pressure = (
            own_current_demand
            + self.QUEUE_PERSISTENCE_WEIGHT * own_persistence
        )

        opposing_pressure = (
            opposing_current_demand
            + self.QUEUE_PERSISTENCE_WEIGHT * opposing_persistence
        )

        base_green = self.BASE_NORMAL_GREEN[phase]

        raw_target = (
            base_green
            + own_pressure
            - opposing_pressure
        )

        # Apply absolute green-time limits.
        raw_target = max(
            self.MIN_NORMAL_GREEN,
            min(self.MAX_NORMAL_GREEN, raw_target)
        )

        previous_target = (
            self.adaptive_phase_target_duration
        )

        # Limit the amount of change at each reassessment.
        lower_target = max(
            self.MIN_NORMAL_GREEN,
            previous_target - self.MAX_GREEN_CHANGE_PER_UPDATE
        )

        upper_target = min(
            self.MAX_NORMAL_GREEN,
            previous_target + self.MAX_GREEN_CHANGE_PER_UPDATE
        )

        target_green = max(
            lower_target,
            min(upper_target, raw_target)
        )

        elapsed = max(
            0.0,
            now - self.adaptive_phase_started
        )

        remaining = max(
            0.1,
            target_green - elapsed
        )

        try:

            traci.trafficlight.setPhaseDuration(
                self.TLS_ID,
                remaining
            )

        except traci.TraCIException as exc:

            self.fail_safe(
                "Unable to apply adaptive signal timing: "
                + str(exc)
            )

            return

        self.adaptive_phase_target_duration = target_green
        self.last_adaptive_update = now

        self.adaptive_timing_records.append(
            (
                now,
                phase,
                own_halted,
                own_approaching,
                opposing_halted,
                opposing_approaching,
                own_persistence,
                opposing_persistence,
                own_pressure,
                opposing_pressure,
                target_green
            )
        )

        print(
            f"[{now:.1f}s] QUEUE-AWARE ADAPTIVE GREEN: "
            f"phase={phase} | "
            f"own_halted={own_halted} | "
            f"own_approaching={own_approaching} | "
            f"opposing_halted={opposing_halted} | "
            f"opposing_approaching={opposing_approaching} | "
            f"own_persistence={own_persistence:.2f} | "
            f"opposing_persistence={opposing_persistence:.2f} | "
            f"own_pressure={own_pressure:.2f} | "
            f"opposing_pressure={opposing_pressure:.2f} | "
            f"target_green={target_green:.1f}s | "
            f"remaining={remaining:.1f}s"
        )

    # ==========================================
    # LANE OCCUPANCY
    # ==========================================

    def lane_occupancy(self, lanes):

        occupied = []

        for lane in sorted(set(lanes)):

            try:
                vehicles = (
                    traci.lane.getLastStepVehicleIDs(lane)
                )
            except traci.TraCIException:
                continue

            if vehicles:
                occupied.append((lane, vehicles))

        return occupied

    def build_priority_state(self, links):

        state = ["r"] * self.SIGNAL_COUNT

        for link in links:

            if not 0 <= link < self.SIGNAL_COUNT:
                raise ValueError(
                    f"Invalid signal link: {link}"
                )

            state[link] = "G"

        return "".join(state)

    def current_conflict_lanes(self):

        return set(
            self.MOVEMENTS[
                self.active_link
            ]["conflict_lanes"]
        )

    def current_emergency_lanes(self):

        return set(
            self.MOVEMENTS[
                self.active_link
            ]["emergency_lanes"]
        )

    def combined_blocker_conflict_lanes(self):

        lanes = self.current_conflict_lanes()

        if self.blocker_movement:
            lanes.update(
                self.blocker_movement["conflict_lanes"]
            )

        return lanes

    # ==========================================
    # SIGNAL AUDITS
    # ==========================================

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

    def audit_blocker_signal(self):

        actual = (
            traci.trafficlight.getRedYellowGreenState(
                self.TLS_ID
            )
        )

        expected = self.blocker_state

        if expected is None:
            return False, "Blocker signal state is missing"

        if actual != expected:
            return False, (
                f"Expected {expected}, got {actual}"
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

    def audit_blocker_conflict_occupancy(self):

        self.conflict_checks += 1

        lanes = self.combined_blocker_conflict_lanes()

        internal_lanes = {
            lane
            for lane in lanes
            if lane.startswith(":")
        }

        occupied_internal = self.lane_occupancy(
            internal_lanes
        )

        if occupied_internal:
            return False, occupied_internal

        actual = (
            traci.trafficlight.getRedYellowGreenState(
                self.TLS_ID
            )
        )

        controlled = (
            traci.trafficlight.getControlledLinks(
                self.TLS_ID
            )
        )

        for lane in sorted(lanes - internal_lanes):

            try:

                vehicles = (
                    traci.lane.getLastStepVehicleIDs(lane)
                )

            except traci.TraCIException as exc:

                return False, [
                    (
                        "APPROACH_LANE_READ_ERROR",
                        lane,
                        str(exc)
                    )
                ]

            if not vehicles:
                continue

            controlling_links = []

            for index, connections in enumerate(controlled):

                for connection in connections:

                    if connection and connection[0] == lane:
                        controlling_links.append(index)
                        break

            if not controlling_links:
                return False, [
                    (
                        "UNMAPPED_APPROACH",
                        lane,
                        vehicles
                    )
                ]

            unsafe_links = [
                (index, actual[index])
                for index in controlling_links
                if actual[index] not in ("r", "R")
            ]

            if unsafe_links:
                return False, [
                    (
                        "APPROACH_NOT_RED",
                        lane,
                        vehicles,
                        unsafe_links
                    )
                ]

            print(
                f"[APPROACH AUDIT] lane={lane} "
                f"vehicles={vehicles} "
                f"controlling_links={controlling_links} "
                f"all_red=True"
            )

        return True, []

    # ==========================================
    # EMERGENCY REQUEST COLLECTION
    # ==========================================

    def collect_emergency_requests(self):

        vehicles = traci.vehicle.getIDList()

        for vehicle_id in vehicles:

            if vehicle_id in self.detected_emergencies:
                continue

            vehicle_type = (
                traci.vehicle.getTypeID(vehicle_id)
            )

            if vehicle_type not in self.EMERGENCY_TYPES:
                continue

            for tls in traci.vehicle.getNextTLS(vehicle_id):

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

                        self.unsupported_logged.add(vehicle_id)

                    break

                movement = self.MOVEMENTS[link_index]

                vehicle_speed = (
                    traci.vehicle.getSpeed(vehicle_id)
                )

                request = {
                    "vehicle_id": vehicle_id,
                    "link": link_index,
                    "movement": movement["name"],
                    "detection_time": self.now(),
                    "distance": float(distance),
                    "speed": float(vehicle_speed),
                }

                self.emergency_queue.append(request)
                self.detected_emergencies.add(vehicle_id)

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

    # ==========================================
    # EMERGENCY VALIDATION
    # ==========================================

    def emergency_still_valid(self, vehicle_id, movement):

        if vehicle_id not in traci.vehicle.getIDList():
            return False

        for tls in traci.vehicle.getNextTLS(vehicle_id):

            if (
                tls[0] == self.TLS_ID
                and tls[1] in movement["links"]
            ):
                return True

        return False

    # ==========================================
    # DYNAMIC BLOCKER DETECTION
    # ==========================================

    def reset_blocker(self):

        self.blocker_id = None
        self.blocker_link = None
        self.blocker_lane = None
        self.blocker_road = None
        self.blocker_movement = None
        self.blocker_state = None

    def detect_blocker(self):

        self.reset_blocker()

        vehicles = traci.vehicle.getIDList()

        if self.emergency_id not in vehicles:
            return False

        emergency_lane = (
            traci.vehicle.getLaneID(self.emergency_id)
        )

        leader = traci.vehicle.getLeader(
            self.emergency_id,
            250.0
        )

        if not leader:
            return False

        blocker_id, gap = leader

        if blocker_id not in vehicles:
            return False

        if gap < 0:
            return False

        blocker_lane = (
            traci.vehicle.getLaneID(blocker_id)
        )

        if blocker_lane != emergency_lane:
            return False

        blocker_type = (
            traci.vehicle.getTypeID(blocker_id)
        )

        if blocker_type in self.EMERGENCY_TYPES:
            return False

        blocker_tls = traci.vehicle.getNextTLS(blocker_id)

        blocker_link = None

        for tls in blocker_tls:

            if tls[0] == self.TLS_ID:
                blocker_link = tls[1]
                break

        if blocker_link is None:
            return False

        controlled = (
            traci.trafficlight.getControlledLinks(
                self.TLS_ID
            )
        )

        if not (
            0 <= blocker_link < len(controlled)
        ):
            return False

        if blocker_link in self.active_movement["links"]:
            return False

        connections = controlled[blocker_link]
        matching = []

        for connection in connections:

            if len(connection) < 2:
                continue

            from_lane = connection[0]
            to_lane = connection[1]

            via_lane = (
                connection[2]
                if len(connection) > 2
                else ""
            )

            if from_lane == blocker_lane:
                matching.append(
                    (from_lane, to_lane, via_lane)
                )

        if len(matching) != 1:

            print(
                "BLOCKER DETECTION REJECTED:"
                " ambiguous controlled connection",
                blocker_link,
                matching
            )

            return False

        from_lane, to_lane, via_lane = matching[0]

        try:

            foes = traci.lane.getFoes(
                from_lane,
                to_lane
            )

        except traci.TraCIException as error:

            self.fail_safe(
                "Unable to inspect blocker conflicts: "
                + str(error)
            )

            return False

        existing_lanes = set(
            traci.lane.getIDList()
        )

        foe_lanes = {
            lane
            for lane in foes
            if lane in existing_lanes
        }

        emergency_lanes = set()

        if via_lane and via_lane in existing_lanes:
            emergency_lanes.add(via_lane)

        self.blocker_id = blocker_id
        self.blocker_link = blocker_link
        self.blocker_lane = blocker_lane

        self.blocker_road = (
            traci.vehicle.getRoadID(blocker_id)
        )

        self.blocker_movement = {
            "name": f"BLOCKER_LINK_{blocker_link}",
            "links": [blocker_link],
            "exit": None,
            "emergency_lanes": emergency_lanes,
            "conflict_lanes": foe_lanes,
        }

        self.blocker_state = (
            self.build_priority_state([blocker_link])
        )

        print("\n====================================")
        print("GENERALIZED BLOCKER DETECTED")
        print("Emergency:", self.emergency_id)
        print("Emergency link:", self.active_link)
        print("Blocking vehicle:", blocker_id)
        print("Blocker link:", blocker_link)
        print("Approach lane:", blocker_lane)
        print(f"Leader gap: {gap:.2f}m")
        print("Blocker signal:", self.blocker_state)
        print("Conflict lanes:", sorted(foe_lanes))
        print("====================================")

        return True

    def blocker_has_cleared(self):

        if self.blocker_id is None:
            return True

        vehicles = traci.vehicle.getIDList()

        if self.blocker_id not in vehicles:
            return True

        lane = traci.vehicle.getLaneID(self.blocker_id)
        road = traci.vehicle.getRoadID(self.blocker_id)

        return (
            lane != self.blocker_lane
            or road != self.blocker_road
        )

    # ==========================================
    # EMERGENCY QUEUE SELECTION
    # ==========================================

    def start_next_emergency(self, reuse_clearance=False):

        while self.emergency_queue:

            self.emergency_queue.sort(
                key=lambda item: (
                    {
                        "AMBULANCE_1": 0,
                        "AMBULANCE_2": 0,
                        "FIRE": 1,
                        "POLICE": 2,
                    }.get(
                        self.MOVEMENTS[item["link"]]["name"],
                        99,
                    ),
                    item["detection_time"],
                )
            )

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

            if (
                self.state == "NORMAL"
                and self.saved_normal_phase is None
            ):

                self.saved_normal_phase = (
                    traci.trafficlight.getPhase(self.TLS_ID)
                )

                self.saved_normal_remaining = max(
                    0.0,
                    traci.trafficlight.getNextSwitch(self.TLS_ID)
                    - self.now()
                )

                print(
                    f"Saved normal phase: "
                    f"{self.saved_normal_phase}, "
                    f"remaining: "
                    f"{self.saved_normal_remaining:.1f}s"
                )

            self.emergency_id = vehicle_id
            self.active_link = link
            self.active_movement = movement

            self.emergency_service_started = self.now()
            self.emergency_green_started = None
            self.recovery_started = None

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
            print(f"Queue wait: {wait_time:.1f}s")
            print("Remaining queue:", len(self.emergency_queue))
            print("Priority state:", self.priority_state)
            print("====================================")

            self.detect_blocker()

            if reuse_clearance:

                self.set_all_red()
                self.state = "ALL_RED_CLEARANCE"

                print(
                    f"[{self.now():.1f}s] "
                    "STATE: ALL_RED_CLEARANCE "
                    "(reused recovery clearance)"
                )

            else:

                self.set_yellow_for_current_greens()
                self.set_state("YELLOW_TRANSITION")

            return True

        self.emergency_id = None
        self.active_link = None
        self.active_movement = None

        self.reset_blocker()

        return False

    # ==========================================
    # SIGNAL TRANSITIONS
    # ==========================================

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

    # ==========================================
    # BLOCKER CLEARING ACTIVATION
    # ==========================================

    def activate_blocker_clearing(self):

        if self.blocker_id is None:

            self.fail_safe("Blocker identity missing")
            return

        if self.blocker_state is None:

            self.fail_safe("Blocker signal configuration missing")
            return

        if self.blocker_id not in traci.vehicle.getIDList():

            self.reset_blocker()
            self.activate_emergency_green()
            return

        if self.blocker_has_cleared():

            self.reset_blocker()
            self.activate_emergency_green()
            return

        print("\n====================================")
        print("BLOCKER-ONLY CLEARING")
        print("Emergency:", self.emergency_id)
        print("Blocker:", self.blocker_id)
        print("Blocker link:", self.blocker_link)
        print("Blocker link: GREEN")
        print("Emergency link: RED")
        print("All other links: RED")
        print("Signal:", self.blocker_state)
        print("====================================")

        traci.trafficlight.setRedYellowGreenState(
            self.TLS_ID,
            self.blocker_state
        )

        valid, result = self.audit_blocker_signal()

        if not valid:

            self.fail_safe(
                "Blocker signal audit failed: "
                + result
            )

            return

        self.blocker_clearing_started = self.now()
        self.set_state("BLOCKER_CLEARING")

        print(
            "Blocker-only signal verified:",
            result
        )

    # ==========================================
    # EMERGENCY GREEN
    # ==========================================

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
        self.emergency_green_started = self.now()

        self.set_state("EMERGENCY_GREEN")

        print("Emergency signal verified:", result)
        print("Active emergency:", self.emergency_id)

    # ==========================================
    # EMERGENCY PASSAGE DETECTION
    # ==========================================

    def emergency_has_passed(self):

        if (
            self.emergency_id
            not in traci.vehicle.getIDList()
        ):
            return True

        current_road = traci.vehicle.getRoadID(
            self.emergency_id
        )

        expected_exit = self.active_movement["exit"]

        if current_road == expected_exit:
            return True

        route = traci.vehicle.getRoute(self.emergency_id)
        current_index = traci.vehicle.getRouteIndex(
            self.emergency_id
        )

        if expected_exit in route:

            exit_index = route.index(expected_exit)

            if current_index > exit_index:
                return True

        return False

    # ==========================================
    # EMERGENCY COMPLETION
    # ==========================================

    def record_completed_emergency(self):

        completed_id = self.emergency_id

        if completed_id:

            completed_at = self.now()

            if self.emergency_service_started is not None:

                duration = (
                    completed_at
                    - self.emergency_service_started
                )

                self.service_duration_records.append(
                    (completed_id, duration)
                )

                print(
                    f"Total emergency service duration: "
                    f"{duration:.1f}s"
                )

            if self.recovery_started is not None:

                duration = (
                    completed_at
                    - self.recovery_started
                )

                self.recovery_duration_records.append(
                    (completed_id, duration)
                )

                print(
                    f"Post-emergency recovery duration: "
                    f"{duration:.1f}s"
                )

            if completed_id not in self.completed_emergencies:

                self.completed_emergencies.append(completed_id)

                print(
                    "Completed emergency request:",
                    completed_id
                )

        self.emergency_id = None
        self.active_link = None
        self.active_movement = None
        self.priority_state = None

        self.emergency_service_started = None
        self.emergency_green_started = None
        self.recovery_started = None

        self.reset_blocker()

    def restore_original_program(self):

        occupied = self.lane_occupancy(
            self.current_emergency_lanes()
        )

        if occupied:

            self.fail_safe(
                "Emergency internal path is still occupied"
            )

            return

        self.set_all_red()
        self.record_completed_emergency()

        traci.trafficlight.setProgram(
            self.TLS_ID,
            self.original_program
        )

        resume_phase = self.saved_normal_phase
        resume_remaining = self.saved_normal_remaining

        if resume_phase is None:
            resume_phase = self.original_phase

        traci.trafficlight.setPhase(
            self.TLS_ID,
            resume_phase
        )

        if resume_remaining is not None:

            traci.trafficlight.setPhaseDuration(
                self.TLS_ID,
                max(0.1, resume_remaining)
            )

        # Preserve the saved normal phase duration.
        # Do not let adaptive timing extend it immediately.
        self.adaptive_phase = resume_phase
        self.adaptive_phase_started = self.now()

        if resume_remaining is not None:
            self.adaptive_phase_target_duration = max(
                0.1,
                resume_remaining
            )
        elif resume_phase in self.BASE_NORMAL_GREEN:
            self.adaptive_phase_target_duration = (
                self.BASE_NORMAL_GREEN[resume_phase]
            )
        else:
            self.adaptive_phase_target_duration = None

        self.last_adaptive_update = self.now()
        self.adaptive_phase_locked = (
            resume_phase in self.BASE_NORMAL_GREEN
        )

        self.saved_normal_phase = None
        self.saved_normal_remaining = None

        self.set_state("NORMAL")

        print("Original B1 program restored.")

    # ==========================================
    # FAIL-SAFE
    # ==========================================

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

    # ==========================================
    # INITIALIZATION
    # ==========================================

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

        existing_lanes = set(traci.lane.getIDList())
        required = set()

        for movement in self.MOVEMENTS.values():

            required.update(movement["conflict_lanes"])
            required.update(movement["emergency_lanes"])

        missing = required - existing_lanes

        if missing:

            raise RuntimeError(
                "Missing monitored lanes: "
                + str(sorted(missing))
            )

        missing_queue_lanes = (
            set(self.queue_monitor_lanes)
            - existing_lanes
        )

        if missing_queue_lanes:

            raise RuntimeError(
                "Missing queue-monitoring lanes: "
                + str(sorted(missing_queue_lanes))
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

        print(
            "Supported movement groups:",
            len({
                movement["name"]
                for movement in self.MOVEMENTS.values()
            })
        )

        print("Blocker detection: DYNAMIC")
        print("Blocker signal: ONE LINK AT A TIME")

        print(
            "Request batch window:",
            self.MAX_REQUEST_BATCH_WINDOW,
            "seconds"
        )

        print(
            "Unique monitored lanes:",
            len(required)
        )

        print(
            "Queue monitoring lanes:",
            len(self.queue_monitor_lanes)
        )

        print("Queue-aware adaptive timing: ENABLED")
        print("Minimum normal green:", self.MIN_NORMAL_GREEN)
        print("Maximum normal green:", self.MAX_NORMAL_GREEN)
        print("Demand reassessment interval:",
              self.DEMAND_RECHECK_INTERVAL)
        print("Approach detection distance:",
              self.APPROACH_DETECTION_DISTANCE)
        print("Halted-car weight:", self.HALTED_CAR_WEIGHT)
        print("Approaching-car weight:", self.APPROACHING_CAR_WEIGHT)
        print("Maximum green adjustment per update:",
              self.MAX_GREEN_CHANGE_PER_UPDATE)
        print("Queue history window:", self.QUEUE_HISTORY_WINDOW)
        print("Queue persistence weight:",
              self.QUEUE_PERSISTENCE_WEIGHT)
        print("Queue pressure decay:", self.QUEUE_PRESSURE_DECAY)

    # ==========================================
    # BLOCKER CLEARING RECOVERY
    # ==========================================

    def begin_blocker_recovery(self):

        blocker_duration = (
            self.now()
            - self.blocker_clearing_started
        )

        self.blocker_duration_records.append(
            (
                self.emergency_id,
                self.blocker_id,
                blocker_duration
            )
        )

        print(
            f"Blocker clearing duration: "
            f"{blocker_duration:.1f}s"
        )

        print("\nBLOCKER CLEARED")
        print("Blocking vehicle:", self.blocker_id)
        print("Emergency vehicle:", self.emergency_id)

        self.set_yellow_for_current_greens()
        self.set_state("BLOCKER_RECOVERY_YELLOW")

    # ==========================================
    # MAIN CONTROLLER
    # ==========================================

    def run(self):

        self.initialize()

        while (
            traci.simulation.getMinExpectedNumber() > 0
            and not self.failed
        ):

            traci.simulationStep()

            now = self.now()

            self.sample_normal_traffic_queues(now)
            self.collect_emergency_requests()

            # ======================================
            # NORMAL + REQUEST BATCHING
            # ======================================

            if self.state == "NORMAL":

                if (
                    self.emergency_id is None
                    and self.emergency_queue
                ):

                    if self.request_batch_started is None:

                        self.request_batch_started = now

                        print(
                            f"[{now:.1f}s] "
                            f"ADAPTIVE BATCH WINDOW: "
                            f"{self.adaptive_batch_window():.2f}s"
                        )

                    if (
                        now - self.request_batch_started
                        >= self.adaptive_batch_window()
                    ):

                        self.request_batch_started = None
                        self.start_next_emergency()

                elif not self.emergency_queue:

                    self.request_batch_started = None

                    # Queue-aware demand reassessment.
                    # The method internally enforces its interval.
                    self.apply_adaptive_normal_timing()

            # ======================================
            # INITIAL YELLOW
            # ======================================

            elif self.state == "YELLOW_TRANSITION":

                if (
                    now - self.state_started
                    >= self.YELLOW_DURATION
                ):

                    self.set_all_red()
                    self.set_state("ALL_RED_CLEARANCE")

            # ======================================
            # INITIAL ALL RED
            # ======================================

            elif self.state == "ALL_RED_CLEARANCE":

                if (
                    now - self.state_started
                    < self.ALL_RED_DURATION
                ):
                    continue

                has_blocker = self.detect_blocker()

                clear, occupied = (
                    self.audit_blocker_conflict_occupancy()
                )

                if not clear:

                    if (
                        now - self.state_started
                        >= self.CLEARANCE_TIMEOUT
                    ):

                        self.fail_safe(
                            "Emergency/blocker conflict lanes "
                            "failed to clear: "
                            + str(occupied)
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

                if has_blocker:
                    self.activate_blocker_clearing()
                else:
                    self.activate_emergency_green()

            # ======================================
            # BLOCKER CLEARING
            # ======================================

            elif self.state == "BLOCKER_CLEARING":

                valid, result = self.audit_blocker_signal()
                self.audit_steps += 1

                if not valid:

                    self.fail_safe(
                        "Blocker signal audit failed: "
                        + result
                    )

                    continue

                clear, occupied = (
                    self.audit_blocker_conflict_occupancy()
                )

                if not clear:

                    self.fail_safe(
                        "Conflict lane occupied during "
                        "blocker-only clearing: "
                        + str(occupied)
                    )

                    continue

                if self.blocker_has_cleared():

                    self.begin_blocker_recovery()
                    continue

                if (
                    now - self.blocker_clearing_started
                    >= self.CLEARANCE_TIMEOUT
                ):

                    self.fail_safe(
                        "Blocking vehicle failed to clear "
                        "within clearance timeout"
                    )

            # ======================================
            # BLOCKER RECOVERY YELLOW
            # ======================================

            elif self.state == "BLOCKER_RECOVERY_YELLOW":

                if (
                    now - self.state_started
                    >= self.YELLOW_DURATION
                ):

                    self.set_all_red()
                    self.set_state("BLOCKER_RECOVERY_ALL_RED")

            # ======================================
            # BLOCKER RECOVERY ALL RED
            # ======================================

            elif self.state == "BLOCKER_RECOVERY_ALL_RED":

                if (
                    now - self.state_started
                    < self.ALL_RED_DURATION
                ):
                    continue

                clear, occupied = (
                    self.audit_blocker_conflict_occupancy()
                )

                if not clear:

                    if (
                        now - self.state_started
                        >= self.CLEARANCE_TIMEOUT
                    ):

                        self.fail_safe(
                            "Conflict lanes failed to clear "
                            "after blocker recovery: "
                            + str(occupied)
                        )

                    continue

                if self.emergency_has_passed():

                    internal_occupied = self.lane_occupancy(
                        self.current_emergency_lanes()
                    )

                    if internal_occupied:
                        continue

                    print(
                        "Emergency vehicle passed during "
                        "blocker clearing."
                    )

                    self.restore_original_program()

                else:

                    if not self.emergency_still_valid(
                        self.emergency_id,
                        self.active_movement
                    ):

                        self.fail_safe(
                            "Emergency vehicle became invalid "
                            "after blocker clearing"
                        )

                        continue

                    self.activate_emergency_green()

            # ======================================
            # EMERGENCY GREEN
            # ======================================

            elif self.state == "EMERGENCY_GREEN":

                valid, result = self.audit_emergency_signal()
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
                        "Conflict lane occupied during priority: "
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

                    if self.emergency_green_started is not None:

                        green_duration = (
                            now - self.emergency_green_started
                        )

                        self.emergency_green_records.append(
                            (
                                self.emergency_id,
                                green_duration
                            )
                        )

                        print(
                            f"Emergency green duration: "
                            f"{green_duration:.1f}s"
                        )

                    self.recovery_started = now

                    self.set_yellow_for_current_greens()
                    self.set_state("RECOVERY_YELLOW")

                elif (
                    now - self.priority_started
                    >= self.PRIORITY_TIMEOUT
                ):

                    self.fail_safe(
                        "Emergency priority timeout"
                    )

            # ======================================
            # EMERGENCY RECOVERY YELLOW
            # ======================================

            elif self.state == "RECOVERY_YELLOW":

                if (
                    now - self.state_started
                    >= self.YELLOW_DURATION
                ):

                    self.set_all_red()
                    self.set_state("RECOVERY_ALL_RED")

            # ======================================
            # EMERGENCY RECOVERY ALL RED
            # ======================================

            elif self.state == "RECOVERY_ALL_RED":

                if (
                    now - self.state_started
                    >= self.ALL_RED_DURATION
                ):

                    if self.emergency_queue:

                        occupied = self.lane_occupancy(
                            self.current_emergency_lanes()
                        )

                        if occupied:

                            self.fail_safe(
                                "Previous emergency internal "
                                "path remains occupied: "
                                + str(occupied)
                            )

                            continue

                        self.record_completed_emergency()

                        if not self.start_next_emergency(
                            reuse_clearance=True
                        ):
                            self.restore_original_program()

                    else:
                        self.restore_original_program()

        self.print_report()

    # ==========================================
    # FINAL REPORT
    # ==========================================

    def print_report(self):

        print("\n====================================")
        print("STAGE 2.20 BALANCED QUEUE-AWARE OPTIMIZATION AUDIT")
        print("====================================")

        print("Final state:", self.state)
        print("Safety failure:", self.failed)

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

        print("Signal audit steps:", self.audit_steps)
        print("Conflict occupancy checks:", self.conflict_checks)

        print("\nEMERGENCY DIAGNOSTIC MEASUREMENTS")

        for record in self.blocker_duration_records:
            print("Blocker duration:", record)

        for record in self.emergency_green_records:
            print("Emergency green duration:", record)

        for record in self.recovery_duration_records:
            print("Recovery duration:", record)

        for record in self.service_duration_records:
            print("Total service duration:", record)

        print("\n====================================")
        print("STAGE 2.20 BALANCED QUEUE-AWARE TIMING RECORDS")
        print("====================================")

        print(
            "Adaptive timing decisions:",
            len(self.adaptive_timing_records)
        )

        for record in self.adaptive_timing_records:

            (
                sim_time,
                phase,
                own_halted,
                own_approaching,
                opposing_halted,
                opposing_approaching,
                own_persistence,
                opposing_persistence,
                own_pressure,
                opposing_pressure,
                green
            ) = record

            print(
                f"Time={sim_time:.1f}s | "
                f"Phase={phase} | "
                f"Own halted={own_halted} | "
                f"Own approaching={own_approaching} | "
                f"Opposing halted={opposing_halted} | "
                f"Opposing approaching={opposing_approaching} | "
                f"Own persistence={own_persistence:.2f} | "
                f"Opposing persistence={opposing_persistence:.2f} | "
                f"Own pressure={own_pressure:.2f} | "
                f"Opposing pressure={opposing_pressure:.2f} | "
                f"Target green={green:.1f}s"
            )

        self.print_queue_monitor_report()

        print("\n====================================")

# ==============================================
# MAIN
# ==============================================

def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42

    config = (
        'stage2_21_multi_seed_robustness/simulation/config/'
        'green_corridor_stage2_21_multi_seed_test.sumocfg'
    )

    tripinfo = (
        f'stage2_21_multi_seed_robustness/simulation/config/stage2_21_seed_{seed}_tripinfo.xml'
    )

    try:
        traci.start([
            r'C:\Program Files\SUMO\bin\sumo.exe',
            '-c',
            config,
            '--seed',
            str(seed),
            '--tripinfo-output',
            tripinfo,
            '--no-step-log',
            'true'
        ])

        controller = GreenCorridorController()
        controller.run()

    finally:
        if traci.isLoaded():
            traci.close()

if __name__ == "__main__":
    main()
