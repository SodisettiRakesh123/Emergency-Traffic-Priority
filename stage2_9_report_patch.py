from pathlib import Path

p = Path("controller/green_corridor_controller_stage2_9_traffic_optimization.py")
s = p.read_text(encoding="utf-8")

s = s.replace(
    "STAGE 2.8 ADAPTIVE BATCHING AUDIT",
    "STAGE 2.9 TRAFFIC OPTIMIZATION DIAGNOSTIC AUDIT",
    1
)

anchor = '''        print(
            "Conflict occupancy checks:",
            self.conflict_checks
        )
'''

addition = '''
        print()
        print("STAGE 2.9 DIAGNOSTIC MEASUREMENTS")

        for record in self.blocker_duration_records:
            print("Blocker duration:", record)

        for record in self.emergency_green_records:
            print("Emergency green duration:", record)

        for record in self.recovery_duration_records:
            print("Recovery duration:", record)

        for record in self.service_duration_records:
            print("Total service duration:", record)

'''

if s.count(anchor) != 1:
    raise RuntimeError("Report insertion anchor not found exactly once")

s = s.replace(anchor, anchor + addition, 1)
p.write_text(s, encoding="utf-8")

print("Stage 2.9 diagnostic report added successfully.")