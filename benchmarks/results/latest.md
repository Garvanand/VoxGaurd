# Measured synthetic workload

Seed 17. Windows-11-10.0.26300-SP0. Python 3.12.0. Wall time includes workload generation. Per-call latency excludes generation.

| Workload | Method | Run | Calls | Events | Calls/s | Events/s | p95 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| sample | keyword | 1 | 60 | 337 | 2870.6 | 16123.5 | 0.82 |
| sample | sequential | 1 | 60 | 337 | 2151.0 | 12081.3 | 1.32 |
| sample | streaming | 1 | 60 | 337 | 61.0 | 342.8 | 300.67 |
| sample | hybrid | 1 | 60 | 337 | 93.3 | 524.2 | 216.93 |
| sample | keyword | 2 | 60 | 337 | 239.5 | 1345.3 | 13.88 |
| sample | sequential | 2 | 60 | 337 | 756.0 | 4245.9 | 4.64 |
| sample | streaming | 2 | 60 | 337 | 33.6 | 188.6 | 472.46 |
| sample | hybrid | 2 | 60 | 337 | 44.2 | 248.5 | 306.02 |
| sample | keyword | 3 | 60 | 337 | 197.7 | 1110.4 | 25.95 |
| sample | sequential | 3 | 60 | 337 | 1296.9 | 7284.5 | 2.03 |
| sample | streaming | 3 | 60 | 337 | 64.6 | 363.0 | 231.00 |
| sample | hybrid | 3 | 60 | 337 | 50.8 | 285.5 | 242.75 |
| burst | hybrid | 1 | 60 | 337 | 111.6 | 626.7 | 484.14 |
| burst | hybrid | 1 | 60 | 337 | 150.1 | 842.8 | 337.70 |
| burst | hybrid | 1 | 60 | 337 | 76.1 | 427.3 | 689.71 |
| long | hybrid | 1 | 12 | 3070 | 7.0 | 1790.9 | 1650.11 |
| policies-x4 | hybrid | 1 | 60 | 337 | 110.3 | 619.6 | 124.55 |
| duplicates-malformed | hybrid | 1 | 60 | 335 | 85.0 | 474.8 | 272.81 |
| scale-engine | hybrid-engine | 1 | 100000 | 528117 | 771.5 | 4074.3 | 4.89 |

The JSON report includes classification, calibration, memory, run variability and the latency boundaries for each path. Zero observed false passes applies only to the sampled traces.

One million calls project to 1296.2 seconds at the measured engine-only rate. This extrapolation excludes storage and network.
