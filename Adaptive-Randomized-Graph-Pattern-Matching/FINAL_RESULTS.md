# Final Results Only

This file contains only the result sets that should be treated as final for presentation and reporting.

## Experiment A: Final 4-node graph-pattern benchmark

Final adaptive configuration: 20 trials, alpha 0.75, exponent 0.65, multiplier 3.0, 50% minimum role coverage activated when a role candidate domain reaches 250 vertices.

| Scale | Method | Recall | Precision | Runtime | Candidates |
|---|---|---:|---:|---:|---:|
| n <= 200 | Exact | 1.0000 | 1.0000 | 0.050 s | 139,243 |
|  | Color-coding | 0.8491 | 1.0000 | 0.301 s | 503,195 |
|  | **Final adaptive** | **0.9897** | **1.0000** | **0.197 s** | **292,283** |
| n = 300 | Exact | 1.0000 | 1.0000 | 0.531 s | 1,425,344 |
|  | Color-coding | 0.8754 | 1.0000 | 3.126 s | 4,997,031 |
|  | **Final adaptive** | **0.9432** | **1.0000** | **1.201 s** | **2,512,975** |
| n = 400 | Exact | 1.0000 | 1.0000 | 1.056 s | 2,948,411 |
|  | Color-coding | 0.8458 | 1.0000 | 6.082 s | 9,782,296 |
|  | **Final adaptive** | **0.9714** | **1.0000** | **2.617 s** | **5,472,230** |
| n = 800 | Exact | 1.0000 | 1.0000 | 4.468 s | 12,461,855 |
|  | Color-coding | 0.8749 | 1.0000 | 24.918 s | 40,418,565 |
|  | **Final adaptive** | **0.9775** | **1.0000** | **11.187 s** | **23,069,482** |

### Final interpretation

For the original 4-node pattern:

- exact pruned backtracking remains the fastest high-recall method;
- final adaptive has much higher recall than color-coding;
- final adaptive also uses substantially less runtime and fewer candidate assignments than color-coding;
- precision remains 1.0 because every reported match is structurally verified.

## Experiment B: Controlled pattern-size scaling

This experiment keeps the graph order and adaptive parameters constant and changes only pattern size.

Common adaptive configuration for k=4,5,6,7: 24 trials, alpha 0.75, exponent 0.65, multiplier 3.0, 50% minimum coverage, threshold 250.

| Pattern size | Recall | Precision | Exact runtime | Adaptive runtime | Exact candidates | Adaptive candidates | Adaptive faster runs |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1.000 | 1.000 | **0.186 s** | 0.667 s | **687,670** | 1,774,343 | 0/10 |
| 5 | 1.000 | 1.000 | **0.388 s** | 0.895 s | **1,472,684** | 2,384,256 | 0/10 |
| 6 | 1.000 | 1.000 | **0.801 s** | 1.102 s | 3,040,816 | **2,928,923** | 0/10 |
| 7 | **1.000** | **1.000** | 1.619 s | **1.305 s** | 6,176,445 | **3,515,458** | **10/10** |

### Final interpretation

- At 4 and 5 nodes, exact search is clearly preferable.
- At 6 nodes, adaptive begins to reduce candidate work, but its repeated randomized trials still cost more wall-clock time.
- At 7 nodes, adaptive reaches a genuine crossover in this controlled stress regime: 100% observed recall/precision, 19.4% lower runtime, and 43.1% fewer candidate assignments.

The controlled scaling study is supplementary evidence about when adaptive search can become preferable. It is not a universal claim about every 7-node pattern.

## One-sentence project conclusion

> Structure-guided randomization substantially improves standard color-coding for the original 4-node task, and a controlled complexity study shows that adaptive sampling can eventually outperform exact search when the pattern becomes difficult enough for exhaustive backtracking while the structural sampling signal remains informative.
