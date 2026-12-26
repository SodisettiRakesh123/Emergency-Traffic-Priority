import xml.etree.ElementTree as ET
import statistics

files = {
    "Stage 2.16": "stage2_16_advanced_optimization/simulation/config/stage2_16_advanced_optimization_tripinfo.xml",
    "Stage 2.17": "stage2_17_adaptive_signal_timing/simulation/config/stage2_17_adaptive_signal_timing_tripinfo.xml",
    "Stage 2.18": "stage2_18_continuous_demand_adaptive/simulation/config/stage2_18_continuous_demand_tripinfo.xml"
}

for name, path in files.items():

    root = ET.parse(path).getroot()

    cars = []
    for vehicle in root.findall("tripinfo"):
        if vehicle.get("id", "").startswith("car"):
            cars.append(vehicle)

    waits = [float(x.get("waitingTime", 0)) for x in cars]
    durations = [float(x.get("duration", 0)) for x in cars]

    print("\n", name)
    print("Normal cars completed:", len(cars))

    if waits:
        print("Total waiting:", round(sum(waits), 2))
        print("Average waiting:", round(statistics.mean(waits), 2))
        print("Maximum waiting:", round(max(waits), 2))
        print("Average duration:", round(statistics.mean(durations), 2))
        print("Maximum duration:", round(max(durations), 2))