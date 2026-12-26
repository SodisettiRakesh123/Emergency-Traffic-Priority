\# Emergency Traffic Priority System using SUMO



\## Project Overview



This project develops and evaluates an Intelligent Emergency Vehicle Priority Control System using \*\*Simulation of Urban Mobility (SUMO)\*\* and Python.



The system aims to reduce emergency vehicle delays while maintaining safe traffic-signal operations and minimizing disruption to normal traffic.



Emergency vehicle priority order:



1\. Ambulance

2\. Fire engine

3\. Police vehicle



The project uses SUMO, TraCI, Python, and adaptive traffic-signal control logic.



\## Main Objectives



\- Detect emergency vehicles approaching an intersection.

\- Give priority to emergency vehicles based on emergency type.

\- Reduce unnecessary waiting time for normal traffic.

\- Identify traffic blockers and conflicting movements.

\- Adapt normal signal timing based on traffic queues.

\- Evaluate fixed-time and adaptive controllers under multiple traffic seeds.



\## Technology Stack



\- Python 3.12

\- SUMO 1.29.0

\- TraCI 1.29.0

\- XML-based SUMO network, route, and configuration files

\- Git and GitHub



\## Project Structure



```text

Emergency-Traffic-Priority/

│

├── .gitignore

│

└── stage2\_24\_scalability\_evaluation/

&#x20;   ├── controller/

&#x20;   │   ├── green\_corridor\_controller\_D4\_fixed.py

&#x20;   │   └── green\_corridor\_controller\_D4\_adaptive.py

&#x20;   │

&#x20;   ├── D2\_40\_normal\_vehicles.rou.xml

&#x20;   ├── D3\_60\_normal\_vehicles.rou.xml

&#x20;   ├── D4\_80\_normal\_vehicles.rou.xml

&#x20;   │

&#x20;   ├── D2/D3/D4 SUMO configuration files

&#x20;   ├── D2/D3/D4 trip information XML outputs

&#x20;   └── Stage 2.24 evaluation report

```



\## Stage 2.24 – Scalability Evaluation



Stage 2.24 evaluates the fixed-time and adaptive traffic-signal controllers under increasing normal traffic demand.



The D4 experiment uses:



\- 80 normal vehicles per simulation.

\- Five random seeds: 7, 21, 42, 84, and 123.

\- Two controller approaches: fixed-time and adaptive.

\- Four emergency vehicles in each simulation.



Each controller was evaluated across all five seeds.



\## D4 Results



\### Normal Traffic Performance



| Metric | Fixed-Time | Adaptive |

|---|---:|---:|

| Total normal vehicles completed | 400 | 400 |

| Total waiting time | 5,346 s | 4,595 s |

| Average waiting time | 13.365 s | 11.4875 s |

| Mean maximum waiting time | 49.4 s | 46.0 s |

| Mean duration | 63.18 s | 61.06 s |



\*\*Key finding:\*\* The adaptive controller reduced pooled normal-traffic waiting time by approximately \*\*14.05%\*\* compared with the fixed-time controller.



Total waiting time saved across the five seeds was \*\*751 seconds\*\*.



\### Emergency Vehicle Performance



The reported emergency waiting times were identical for both controllers across the five seeds:



| Emergency Vehicle | Waiting Time |

|---|---:|

| Ambulance 1 | 0 seconds |

| Ambulance 2 | 7–10 seconds |

| Police | 54–57 seconds |

| Fire engine | 14–15 seconds |



All four emergency vehicles completed their trips in every evaluated simulation.



\## Important Evaluation Limitation



The controller source files contain signal-audit and conflict-occupancy checking logic.



However, runtime audit logs for all ten D4 simulations were not available during the results review. Therefore, runtime safety-audit success across all simulations has \*\*not yet been independently verified\*\*.



The reported performance results should not be interpreted as proof of zero runtime safety violations.



\## Running the D4 Controllers



Run commands from the project root with the Python virtual environment activated.



Fixed-time controller:



```cmd

python stage2\_24\_scalability\_evaluation\\controller\\green\_corridor\_controller\_D4\_fixed.py 21

```



Adaptive controller:



```cmd

python stage2\_24\_scalability\_evaluation\\controller\\green\_corridor\_controller\_D4\_adaptive.py 21

```



Replace `21` with another evaluated seed when required.



SUMO and the required project configuration and route files must be installed and available at their configured paths.



\## Future Improvements



\- Complete runtime safety-audit verification across all seeds.

\- Evaluate additional traffic-demand levels.

\- Improve police and fire vehicle waiting times.

\- Test more random seeds.

\- Evaluate real-time GPS-based emergency vehicle tracking.

\- Investigate deployment with real traffic-signal hardware.



\## Repository



GitHub: https://github.com/SodisettiRakesh123/Emergency-Traffic-Priority



\## Project Status



Stage 2.24 scalability evaluation and D4 fixed-versus-adaptive performance comparison have been committed to the repository.



Further development and validation are ongoing.

