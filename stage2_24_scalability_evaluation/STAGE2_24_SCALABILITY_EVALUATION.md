\# STAGE 2.24 – EXTENDED TRAFFIC DEMAND AND SCALABILITY EVALUATION



\## 1. Project Overview



\*\*Project:\*\* AI-Based Emergency Green Corridor and Adaptive Traffic Signal Control Using SUMO



\*\*Evaluation Stage:\*\* Stage 2.24 – Extended Traffic Demand and Scalability Evaluation



\*\*Adaptive Controller:\*\* Stage 2.21 – Balanced Queue-Aware Adaptive Signal Timing



\*\*Baseline Controller:\*\* Stage 2.22 – Fixed-Time Baseline



\*\*Simulation Platform:\*\* SUMO 1.29.0, Python 3.12.7 and TraCI



\*\*Network:\*\* fourway\_stage2\_14\_optimized.net.xml



\## 2. Research Objective



The objective is to evaluate how the adaptive emergency traffic controller performs under increasing normal traffic demand.



The experiment will investigate:



1\. Whether adaptive timing maintains its waiting-time advantage under heavier traffic.

2\. How increasing vehicle demand affects average waiting time.

3\. Whether traffic congestion increases disproportionately at higher demand.

4\. Whether emergency vehicle priority remains effective.

5\. Whether signal safety and recovery checks continue to pass.

6\. Whether the controller can handle increased traffic without significant performance degradation.



\## 3. Experimental Design



Two controllers will be compared:



\- Stage 2.21: adaptive queue-aware signal timing.

\- Stage 2.22: fixed-time normal signal timing.



Only normal traffic demand will change between scenarios.



Emergency vehicle movements, emergency priority rules, network configuration, simulation duration and other experimental settings will be kept consistent wherever possible.



\### Traffic Demand Scenarios



| Scenario | Normal Vehicles | Emergency Vehicles | Total Vehicles |

|---|---:|---:|---:|

| D1 – Baseline | 20 | 4 | 24 |

| D2 – Moderate | 40 | 4 | 44 |

| D3 – High | 60 | 4 | 64 |

| D4 – Very High | 80 | 4 | 84 |



The scenarios will use the same four random seeds:



\- Seed 7

\- Seed 21

\- Seed 42

\- Seed 100



\### Planned Experiment Count



| Parameter | Value |

|---|---:|

| Traffic demand scenarios | 4 |

| Controllers | 2 |

| Random seeds | 4 |

| Runs per configuration | 1 |

| Total planned simulation runs | 32 |



Each controller will receive identical route and demand inputs for the corresponding scenario and seed.



\## 4. Simulation Configuration



The following settings will be controlled:



\- SUMO network: fourway\_stage2\_14\_optimized.net.xml

\- Simulation duration: initially 300 seconds, subject to demand and completion checks.

\- Emergency vehicles: 4 per run.

\- Normal vehicle demand: 20, 40, 60 and 80.

\- Random seeds: 7, 21, 42 and 100.

\- Emergency priority: unchanged.

\- Blocker detection and clearing: unchanged.

\- Yellow and all-red transitions: unchanged.

\- Signal recovery: unchanged.

\- Adaptive controller parameters: unchanged from Stage 2.21.

\- Fixed-time controller behavior: unchanged from Stage 2.22.



If the higher-demand scenarios require a longer simulation duration, both controllers must use the same extended duration for that scenario.



\## 5. Performance Metrics



\### A. Normal Traffic Metrics



1\. Number of normal vehicles completed.

2\. Total normal-vehicle waiting time.

3\. Average waiting time per completed normal vehicle.

4\. Maximum waiting time.

5\. Average trip duration.

6\. Maximum trip duration.

7\. Number of unfinished vehicles.

8\. Traffic queue length and queue persistence.



\### B. Emergency Vehicle Metrics



1\. Emergency vehicle completion rate.

2\. Ambulance waiting time.

3\. Fire vehicle waiting time.

4\. Police vehicle waiting time.

5\. Emergency service duration.

6\. Pending emergency requests at simulation end.



\### C. Safety Metrics



1\. Final traffic signal state.

2\. Signal safety failure flag.

3\. Signal audit count.

4\. Conflict occupancy checks.

5\. Emergency queue recovery.

6\. Successful restoration to NORMAL state.



\### D. Scalability Metrics



1\. Simulation execution time.

2\. Number of vehicles processed.

3\. Average waiting-time growth as demand increases.

4\. Difference between adaptive and fixed-time performance.

5\. Completion rate at each traffic demand level.



\## 6. Comparison Method



For each demand scenario and random seed:



\- Run the adaptive controller.

\- Run the fixed-time baseline.

\- Use identical network and route inputs.

\- Record all simulation results.

\- Extract trip information from SUMO tripinfo XML files.

\- Compare normal traffic and emergency performance.



Waiting-time improvement will be calculated as:



((Fixed-time waiting - Adaptive waiting) / Fixed-time waiting) × 100



A positive value indicates an improvement from adaptive timing.



\## 7. Planned Results Table



The following table will be populated after the simulations are completed.



| Demand | Controller | Vehicles Completed | Total Waiting | Average Waiting | Average Duration |

|---|---|---|---|---|---|

| 20 normal | Adaptive | Pending | Pending | Pending | Pending |

| 20 normal | Fixed-time | Pending | Pending | Pending | Pending |

| 40 normal | Adaptive | Pending | Pending | Pending | Pending |

| 40 normal | Fixed-time | Pending | Pending | Pending | Pending |

| 60 normal | Adaptive | Pending | Pending | Pending | Pending |

| 60 normal | Fixed-time | Pending | Pending | Pending | Pending |

| 80 normal | Adaptive | Pending | Pending | Pending | Pending |

| 80 normal | Fixed-time | Pending | Pending | Pending | Pending |



\## 8. Validation Criteria



The experiment will be considered successfully executed when:



1\. All planned simulation runs have been attempted.

2\. Each adaptive and fixed-time pair uses identical traffic inputs.

3\. Tripinfo XML files are generated and validated.

4\. Normal vehicle completion statistics are extracted.

5\. Emergency vehicle results are recorded.

6\. Signal safety and recovery reports are inspected.

7\. Any unfinished vehicles or incomplete simulations are documented.

8\. Comparative statistics are calculated for every demand level.



A scenario with unfinished vehicles must not be reported as if all vehicles completed successfully.



\## 9. Expected Research Questions



The experiment will answer:



\- Does adaptive queue-aware timing outperform fixed-time control at moderate traffic demand?

\- Does the advantage increase or decrease under heavy traffic?

\- At what demand level does congestion become significant?

\- Does emergency vehicle performance remain stable as normal traffic increases?

\- Can the controller maintain safe signal transitions and recovery under higher demand?



These are research questions, not assumed results.



\## 10. Limitations



1\. The evaluation uses a single four-way intersection network.

2\. The experiment uses a limited set of random seeds.

3\. Only four traffic demand levels are initially planned.

4\. The simulation does not represent every real-world driving behavior.

5\. SUMO results do not independently establish real-world traffic safety.

6\. Additional network configurations and traffic patterns will be necessary for broader validation.



\## 11. Final Evaluation Status



\*\*Stage 2.24 status:\*\* EXPERIMENT PLAN DOCUMENTED – SIMULATIONS NOT YET RUN.



\*\*Previous stages preserved:\*\* Stage 2.21, Stage 2.22 and Stage 2.23.



\*\*Next action:\*\* Prepare controlled traffic-demand scenarios and validate the route files before executing the 32 planned simulation runs.



\*\*Next milestone:\*\* Stage 2.25 – High-Density Traffic Optimization and Performance Analysis.


## FINAL FIVE-SEED D4 FIXED VS ADAPTIVE RESULTS

Seeds: 7, 21, 42, 84, 123
Normal vehicles per seed: 80
Total normal vehicles per controller: 400

| Seed | Fixed avg wait (s) | Adaptive avg wait (s) | Reduction |
|---|---:|---:|---:|
| 7 | 13.64 | 12.26 | 10.12% |
| 21 | 13.15 | 10.89 | 17.19% |
| 42 | 13.11 | 10.94 | 16.55% |
| 84 | 13.70 | 12.01 | 12.34% |
| 123 | 13.22 | 11.34 | 14.22% |

### Aggregate results

| Metric | Fixed | Adaptive |
|---|---:|---:|
| Completed normal vehicles | 400 | 400 |
| Total waiting time | 5346 s | 4595 s |
| Mean waiting per vehicle | 13.365 s | 11.488 s |
| Mean average duration | 63.18 s | 61.06 s |
| Mean maximum waiting per seed | 49.4 s | 46.0 s |

Total waiting-time reduction: 751 seconds.
Pooled average waiting-time reduction: approximately 14.05%.
Average travel-duration reduction: approximately 3.36%.

### Emergency vehicle results

All four emergency vehicles completed in all five seeds. Fixed and adaptive emergency waiting times and durations were identical in the extracted tripinfo files.

### Safety validation

Both controller source files contain emergency signal audits, conflict occupancy audits, and blocker conflict occupancy audits. Source-code checks confirm these audit functions are present. Runtime safety success across all ten simulations must be confirmed from their actual controller execution outputs; source-code presence alone does not prove zero safety failures.

### Conclusion

Under the tested demand and five random seeds, D4 adaptive timing reduced normal traffic waiting while preserving the measured emergency vehicle results.
