\# Stage 2.15 – Emergency Traffic Priority Controller



\## 1. Project Overview



Stage 2.15 is a SUMO-based simulation of an Intelligent Emergency Vehicle Corridor System (IEVCS).



The system dynamically detects approaching emergency vehicles, prioritizes their movements, identifies traffic blockers, and temporarily modifies traffic signals to support emergency vehicle passage.



\*\*This is an experimental traffic simulation, not a real-world traffic control deployment.\*\*



\## 2. Emergency Priority



Priority order:



1\. Ambulance

2\. Fire engine

3\. Police



Vehicles of the same emergency category are handled using FIFO queue ordering.



\## 3. System Architecture



\- Simulation engine: SUMO 1.29.0

\- Programming language: Python 3.12.7

\- Traffic interface: TraCI

\- Network: Four-way intersection with B1 traffic signal

\- Controlled signal links: 20

\- Supported emergency movement groups: 4

\- Blocker detection: Dynamic

\- Blocker clearing: One link at a time



\## 4. Main Features



\- Emergency vehicle detection and queue management.

\- Emergency priority selection.

\- Dynamic traffic blocker detection.

\- Blocker-only green signal.

\- Yellow transition and all-red clearance.

\- Signal-aware conflict occupancy auditing.

\- External approach lane safety checks.

\- Emergency green signal activation.

\- Post-emergency recovery.

\- Original traffic signal program restoration.



\## 5. Checkpoint Files



\- `controller/green\_corridor\_controller\_stage2\_15\_mixed\_traffic.py`

\- `controller/green\_corridor\_controller\_stage2\_15\_diagnostic.py`

\- `simulation/config/green\_corridor\_stage2\_15\_mixed\_traffic\_test.sumocfg`

\- `simulation/routes/green\_corridor\_stage2\_15\_mixed\_traffic\_test.rou.xml`

\- `simulation/network/fourway\_stage2\_14\_optimized.net.xml`



\## 6. Verified Simulation Results



Test scenario: 4 emergency vehicles and 20 normal traffic vehicles.



| Metric | Result |

|---|---:|

| Emergency vehicles completed | 4/4 |

| Safety failure | False |

| Pending emergency queue | 0 |

| Signal audit steps | 23 |

| Conflict occupancy checks | 29 |

| Original signal restored | 95 seconds |



\### Emergency vehicle results



| Vehicle | Queue wait | Service duration |

|---|---:|---:|

| Ambulance 1 | 1 s | 24 s |

| Ambulance 2 | 24 s | 13 s |

| Fire engine | 16 s | 15 s |

| Police | 53 s | 9 s |



\### Blocker clearing results



| Emergency vehicle | Blocker | Clearing duration |

|---|---|---:|

| Ambulance 1 | car5 | 5 s |

| Fire engine | car1 | 1 s |



\## 7. Safety Audit Improvements



The conflict occupancy audit distinguishes between:



\- Internal junction lanes, which must be clear.

\- External approach lanes, whose vehicles may safely wait behind red signals.



External approach lanes are checked against their controlling traffic signal links. If an occupied approach lane cannot be read, has no controlling links, or has a non-red controlling signal, the audit fails safely.



\## 8. Execution



Run from the `stage2\_15\_checkpoint` directory:



```cmd

python controller\\green\_corridor\_controller\_stage2\_15\_mixed\_traffic.py

```



\## 9. Known Limitations



\- Results are limited to the configured SUMO simulation scenario.

\- Emergency detection is currently simulation-based.

\- Real GPS-based emergency vehicle tracking is not yet integrated.

\- Real-world road testing and safety validation have not been performed.

\- Simulation success does not establish deployment readiness.



\## 10. Checkpoint Status



\*\*Stage 2.15: Successfully tested and independently reproduced from the checkpoint directory on 24 December 2026.\*\*



This checkpoint preserves the controller, network, route, configuration, and diagnostic implementation for future development.
