
import heapq
import itertools

PRIORITY = {
    "ambulance": 1,
    "fire": 2,
    "police": 3
}

class EmergencyScheduler:

    def __init__(self):
        self.queue = []
        self.counter = itertools.count()

    def add_vehicle(self, vehicle_id, vehicle_type, arrival_time):

        if vehicle_type not in PRIORITY:
            return

        priority = PRIORITY[vehicle_type]
        fifo_order = next(self.counter)

        heapq.heappush(
            self.queue,
            (priority, arrival_time, fifo_order, vehicle_id)
        )

        print(
            f"ADDED: {vehicle_id} | "
            f"Type: {vehicle_type} | "
            f"Priority: {priority} | "
            f"Arrival: {arrival_time}"
        )

    def get_next_vehicle(self):

        if not self.queue:
            return None

        return heapq.heappop(self.queue)[3]

    def show_queue(self):

        print("\n--- EMERGENCY PRIORITY QUEUE ---")

        for priority, arrival, order, vehicle in sorted(self.queue):
            print(
                f"{vehicle} | Priority: {priority} | Arrival: {arrival}"
            )


if __name__ == "__main__":

    scheduler = EmergencyScheduler()

    scheduler.add_vehicle("police1", "police", 1)
    scheduler.add_vehicle("ambulance1", "ambulance", 2)
    scheduler.add_vehicle("fire1", "fire", 3)
    scheduler.add_vehicle("ambulance2", "ambulance", 4)
    scheduler.add_vehicle("ambulance3", "ambulance", 5)

    scheduler.show_queue()

    print("\n--- SERVICE ORDER ---")

    while True:
        vehicle = scheduler.get_next_vehicle()

        if vehicle is None:
            break

        print("NEXT:", vehicle)
