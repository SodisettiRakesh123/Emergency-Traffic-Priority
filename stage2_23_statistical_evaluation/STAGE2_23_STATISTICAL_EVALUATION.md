\# STAGE 2.23 – STATISTICAL PERFORMANCE EVALUATION



\## 1. Project Overview



\*\*Project:\*\* AI-Based Emergency Green Corridor and Adaptive Traffic Signal Control Using SUMO



\*\*Evaluation Stage:\*\* Stage 2.23 – Statistical Performance Evaluation



\*\*Compared Controllers:\*\*

\- Stage 2.21 – Balanced Queue-Aware Adaptive Signal Timing

\- Stage 2.22 – Fixed-Time Baseline



\*\*Simulation Platform:\*\* SUMO 1.29.0 with Python and TraCI



\*\*Simulation Duration:\*\* 300 seconds per run



\*\*Random Seeds:\*\* 7, 21, 42 and 100



\*\*Network:\*\* fourway\_stage2\_14\_optimized.net.xml



\## 2. Evaluation Objectives



The objectives of this evaluation are:



1\. Compare adaptive queue-aware signal timing against fixed-time signal timing.

2\. Measure normal-vehicle waiting time and trip duration.

3\. Evaluate performance across multiple random seeds.

4\. Verify emergency vehicle completion and response waiting times.

5\. Compare signal safety and controller recovery outcomes.

6\. Determine whether adaptive timing provides measurable benefits over fixed-time operation.



\## 3. Experimental Methodology



Both controllers were evaluated using the same simulation network, traffic route scenario, simulation duration and four random seeds.



Each simulation contained:

\- 20 normal vehicles.

\- 4 emergency vehicles.

\- Ambulance, fire and police emergency movements.

\- The same emergency priority and blocker-handling mechanisms.



The Stage 2.22 fixed-time baseline was created by copying the Stage 2.20 controller and disabling only the adaptive normal-green timing call.



Emergency priority handling, blocker detection, signal transitions, recovery, queue monitoring and adaptive emergency request batching were retained.



The fixed-time controller recorded zero adaptive normal-timing decisions.



This design isolates the effect of adaptive normal-green timing more effectively than comparing controllers with different emergency-handling logic.



\## 4. Normal Traffic Performance – Per-Seed Results



| Seed | Adaptive Total Waiting | Fixed-Time Total Waiting | Waiting Reduction |

|---|---:|---:|---:|

| 7 | 336 s | 344 s | 8 s |

| 21 | 258 s | 289 s | 31 s |

| 42 | 257 s | 291 s | 34 s |

| 100 | 284 s | 341 s | 57 s |

| \*\*Total\*\* | \*\*1,135 s\*\* | \*\*1,265 s\*\* | \*\*130 s\*\* |



Adaptive timing reduced total normal-vehicle waiting time in all four tested seeds.



\## 5. Aggregate Statistical Results



A total of 80 normal vehicles completed their trips under each controller across the four simulation runs.



| Performance Metric | Adaptive Controller | Fixed-Time Controller |

|---|---:|---:|

| Normal vehicles completed | 80 | 80 |

| Total waiting time | 1,135 s | 1,265 s |

| Average waiting per vehicle | 14.19 s | 15.81 s |

| Average trip duration | 64.28 s | 66.01 s |

| Average maximum waiting per seed | 46.75 s | 49.00 s |



\### Waiting Time Improvement



Total waiting-time reduction:



(1,265 - 1,135) = 130 seconds



Percentage reduction:



((1,265 - 1,135) / 1,265) × 100 = 10.28%



Therefore, the adaptive controller reduced aggregate normal-vehicle waiting time by approximately 10.28%.



\### Average Trip Duration Improvement



Fixed-time average trip duration: 66.01 seconds.



Adaptive average trip duration: 64.28 seconds.



The adaptive controller reduced average trip duration by approximately 1.74 seconds per vehicle.



\## 6. Seed-Level Statistical Analysis



The mean total waiting time across the four seeds was:



\- Adaptive controller: 283.75 seconds.

\- Fixed-time controller: 316.25 seconds.



The mean reduction was 32.50 seconds per simulation seed.



Sample standard deviation of total waiting time across the four seeds:



\- Adaptive controller: 37.01 seconds.

\- Fixed-time controller: 30.35 seconds.



These standard deviations describe variation among the four tested seed-level results. They are descriptive statistics and do not establish statistical significance.



\## 7. Emergency Vehicle Performance



All four emergency vehicles completed their journeys in every tested simulation.



\### Emergency Waiting-Time Comparison



| Seed | Controller | Ambulance 1 | Ambulance 2 | Fire | Police |

|---|---|---:|---:|---:|---:|

| 7 | Adaptive | 1 s | 22 s | 13 s | 53 s |

| 7 | Fixed-time | 1 s | 22 s | 13 s | 53 s |

| 21 | Adaptive | 1 s | 23 s | 15 s | 52 s |

| 21 | Fixed-time | 1 s | 23 s | 15 s | 52 s |

| 42 | Adaptive | 1 s | 24 s | 16 s | 53 s |

| 42 | Fixed-time | 1 s | 24 s | 16 s | 53 s |

| 100 | Adaptive | 1 s | 23 s | 15 s | 53 s |

| 100 | Fixed-time | 1 s | 23 s | 15 s | 53 s |



The emergency waiting-time results were identical between the two controllers for each corresponding seed.



\### Emergency Completion



\- Adaptive controller: 16 of 16 emergency trips completed.

\- Fixed-time controller: 16 of 16 emergency trips completed.



\## 8. Signal Safety and Recovery Evaluation



The following results were observed in all tested simulations:



| Safety Metric | Adaptive | Fixed-Time |

|---|---:|---:|

| Final signal state | NORMAL | NORMAL |

| Safety failure | False | False |

| Pending emergency queue | Empty | Empty |

| Signal audit steps | 23 | 23 |

| Conflict occupancy checks | 29 | 29 |

| Emergency completion | 4/4 per run | 4/4 per run |



The fixed-time controller recorded zero adaptive normal-timing decisions.



Both controllers successfully completed the tested emergency scenarios and returned to their normal signal state.



These results represent simulation audit outcomes, not certification of real-world traffic safety.



\## 9. Key Findings



1\. Adaptive queue-aware timing reduced total normal-vehicle waiting time in all four tested random seeds.

2\. Aggregate normal-vehicle waiting time decreased by 130 seconds, representing a 10.28% reduction.

3\. Average normal-vehicle waiting time decreased from 15.81 seconds to 14.19 seconds.

4\. Average trip duration decreased from 66.01 seconds to 64.28 seconds.

5\. Emergency vehicle completion and corresponding emergency waiting times remained identical between the two controllers.

6\. Both controllers passed the reported signal safety and recovery checks in all four tested runs.

7\. The results indicate that adaptive normal-green timing can improve normal traffic performance without degrading the measured emergency response outcomes in this experimental scenario.



\## 10. Limitations



1\. Only four random seeds were evaluated.

2\. The experiment used one road network and one traffic-demand scenario.

3\. The simulation duration was limited to 300 seconds.

4\. The results are based on SUMO simulation and do not establish real-world deployment performance.

5\. No formal hypothesis test or confidence interval was used to establish statistical significance.

6\. Additional traffic densities, emergency arrival patterns, network configurations and random seeds are required for broader validation.



\## 11. Final Conclusion



Stage 2.23 evaluates the performance of the Stage 2.21 balanced queue-aware adaptive controller against the Stage 2.22 fixed-time baseline.



Across four random seeds and 80 completed normal-vehicle trips per controller, the adaptive controller reduced aggregate normal-vehicle waiting time from 1,265 seconds to 1,135 seconds, achieving a 10.28% reduction.



Average trip duration also improved, while emergency completion, emergency waiting times and the reported signal safety audit outcomes remained unchanged.



The experimental results support the effectiveness of adaptive queue-aware normal-green timing for the tested SUMO emergency green corridor scenario.



Further multi-seed and multi-demand experiments are recommended before making broader performance claims.



\---



\*\*STAGE 2.23 STATUS: FOUR-SEED STATISTICAL EVALUATION DOCUMENTED\*\*



\*\*Previous Stages Preserved:\*\* Stage 2.21 and Stage 2.22



\*\*Next Recommended Stage:\*\* Stage 2.24 – Extended Traffic Demand and Scalability Evaluation
