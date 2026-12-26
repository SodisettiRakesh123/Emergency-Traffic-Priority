
import traci

from controller.green_corridor_controller_stage2_3 import (
    GreenCorridorController
)


# ============================================================
# CONFIGURATION
# ============================================================

CONFIG = (
    "simulation/config/"
    "green_corridor_mixed_traffic_test.sumocfg"
)

FIRE_ID = "corridor_fire_1"

FIRE_INTERNAL_LANE = ":B1_15_0"

FIRE_CONFLICT_LANES = [
    ":B1_1_0",
    ":B1_1_1"
]

B1_INCOMING_EDGE = "B2B1"
FIRE_APPROACH_LANE = "A1B1_0"


# ============================================================
# VEHICLE EXISTENCE
# ============================================================

def vehicle_exists(vehicle_id):

    return vehicle_id in traci.vehicle.getIDList()


# ============================================================
# B2B1 APPROACH MONITOR
# ============================================================

def inspect_b2b1_approach():

    vehicles = []

    try:

        vehicle_ids = traci.edge.getLastStepVehicleIDs(
            B1_INCOMING_EDGE
        )

        for vehicle_id in vehicle_ids:

            vehicles.append({
                "id": vehicle_id,
                "lane": traci.vehicle.getLaneID(vehicle_id),
                "position": round(
                    traci.vehicle.getLanePosition(vehicle_id), 2
                ),
                "speed": round(
                    traci.vehicle.getSpeed(vehicle_id), 2
                )
            })

    except traci.TraCIException as error:

        print("[B2B1 APPROACH ERROR]", error)

    print("[B2B1 APPROACH]", vehicles)


# ============================================================
# FIRE VEHICLE PARAMETERS
# ============================================================

def inspect_fire_parameters():

    if not vehicle_exists(FIRE_ID):
        return

    try:

        print(
            "[FIRE VEHICLE PARAMETERS]",
            "Max speed:",
            traci.vehicle.getMaxSpeed(FIRE_ID),
            "| Speed factor:",
            traci.vehicle.getSpeedFactor(FIRE_ID),
            "| Acceleration:",
            traci.vehicle.getAccel(FIRE_ID),
            "| Deceleration:",
            traci.vehicle.getDecel(FIRE_ID),
            "| Speed mode:",
            traci.vehicle.getSpeedMode(FIRE_ID),
            "| Waiting time:",
            traci.vehicle.getWaitingTime(FIRE_ID)
        )

        print(
            "[FIRE LEADER]",
            traci.vehicle.getLeader(FIRE_ID, 200)
        )

        print(
            "[FIRE LANE DETAILS]",
            "Lane max speed:",
            traci.lane.getMaxSpeed(FIRE_APPROACH_LANE),
            "| Lane vehicles:",
            traci.lane.getLastStepVehicleIDs(
                FIRE_APPROACH_LANE
            )
        )

    except traci.TraCIException as error:

        print("[FIRE PARAMETER ERROR]", error)


# ============================================================
# FIRE MOVEMENT DIAGNOSTICS
# ============================================================

def inspect_fire_movement():

    if not vehicle_exists(FIRE_ID):
        return

    try:

        road = traci.vehicle.getRoadID(FIRE_ID)

        lane = traci.vehicle.getLaneID(FIRE_ID)

        position = round(
            traci.vehicle.getLanePosition(FIRE_ID), 2
        )

        speed = round(
            traci.vehicle.getSpeed(FIRE_ID), 2
        )

        signal_state = (
            traci.trafficlight.getRedYellowGreenState("B1")
        )

        internal_vehicles = (
            traci.lane.getLastStepVehicleIDs(
                FIRE_INTERNAL_LANE
            )
        )

        print(
            "[FIRE MOVEMENT]",
            "Road:", road,
            "| Lane:", lane,
            "| Position:", position,
            "| Speed:", speed,
            "| B1 Signal:", signal_state,
            "| Fire Internal Lane:", internal_vehicles
        )

        # Incoming conflicting traffic
        inspect_b2b1_approach()

        # Vehicle parameters and leader
        inspect_fire_parameters()

        # Next traffic lights
        print(
            "[FIRE NEXT TLS]",
            traci.vehicle.getNextTLS(FIRE_ID)
        )

        # Actual route
        print(
            "[FIRE ROUTE]",
            traci.vehicle.getRoute(FIRE_ID),
            "| Route Index:",
            traci.vehicle.getRouteIndex(FIRE_ID)
        )

        # SUMO best lane information
        print(
            "[FIRE BEST LANES]",
            traci.vehicle.getBestLanes(FIRE_ID)
        )

    except traci.TraCIException as error:

        print("[FIRE MOVEMENT ERROR]", error)


# ============================================================
# MAIN DIAGNOSTIC
# ============================================================

def main():

    controller = None

    print("\n==============================================")
    print("FIRE PRIORITY RUNTIME DIAGNOSTIC")
    print("STAGE 2.3 - VEHICLE CONSTRAINT INSPECTION")
    print("==============================================\n")

    try:

        # ----------------------------------------------------
        # START SUMO
        # ----------------------------------------------------

        traci.start([
            "sumo",
            "-c",
            CONFIG,
            "--no-step-log",
            "true"
        ])

        print("[SUMO] Simulation started successfully.")

        # ----------------------------------------------------
        # CREATE CONTROLLER
        # ----------------------------------------------------

        controller = GreenCorridorController()

        # ----------------------------------------------------
        # SAVE ORIGINAL METHODS
        # ----------------------------------------------------

        original_lane_occupancy = (
            controller.lane_occupancy
        )

        original_emergency_has_passed = (
            controller.emergency_has_passed
        )

        # ----------------------------------------------------
        # WRAP LANE OCCUPANCY
        # ----------------------------------------------------

        def debug_lane_occupancy(*args, **kwargs):

            result = original_lane_occupancy(
                *args,
                **kwargs
            )

            emergency_id = getattr(
                controller,
                "emergency_id",
                None
            )

            if emergency_id == FIRE_ID:

                print(
                    "[FIRE LANE CHECK]",
                    "Lanes:",
                    args[0] if args else None,
                    "| Occupancy:",
                    result
                )

            return result

        controller.lane_occupancy = debug_lane_occupancy

        # ----------------------------------------------------
        # WRAP EMERGENCY EXIT CHECK
        # ----------------------------------------------------

        def debug_emergency_has_passed(
            *args,
            **kwargs
        ):

            result = original_emergency_has_passed(
                *args,
                **kwargs
            )

            emergency_id = getattr(
                controller,
                "emergency_id",
                None
            )

            if emergency_id == FIRE_ID:

                print(
                    "[FIRE EXIT CHECK]",
                    "Passed:",
                    result
                )

                inspect_fire_movement()

            return result

        controller.emergency_has_passed = (
            debug_emergency_has_passed
        )

        # ----------------------------------------------------
        # RUN CONTROLLER
        # ----------------------------------------------------

        print(
            "[CONTROLLER] Starting emergency priority controller."
        )

        controller.run()

        print("\n[CONTROLLER] Execution completed.")

    except Exception as error:

        print("\n[DIAGNOSTIC ERROR]")

        print(
            type(error).__name__,
            ":",
            error
        )

        raise

    finally:

        try:

            if traci.isLoaded():

                traci.close()

                print("[SUMO] Simulation closed.")

        except Exception as close_error:

            print(
                "[SUMO CLOSE ERROR]",
                close_error
            )

        print("\n==============================================")
        print("FIRE DIAGNOSTIC FINISHED")
        print("==============================================")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()
