# Adaptive Randomized Graph Pattern Matching

A clean, final version of the CS 262 research project by **Akshitha Boddupalli and Keyaba Gohil**.

This repository contains only the final algorithm, the final result sets, reproducible experiment scripts, tests, and the final presentation. Historical experiment folders and superseded intermediate outputs were intentionally removed so a new reader can understand the project without mixing old and final results.

## 1. Project question

We study labeled graph pattern matching: find every occurrence of a small relationship pattern inside a larger graph.

The main 4-node target pattern is:

```text
0 --friend---- 1
|               |
family       coworker
|               |
3 --friend---- 2
```

We compare three methods:

1. **Exact search**: complete pruned backtracking, used as ground truth.
2. **Randomized color-coding**: standard randomized baseline.
3. **Final adaptive randomized search**: role-aware weighted random sampling plus domain-adaptive coverage.

## 2. Final adaptive algorithm

The final method uses the same exact structural verification as the other methods, but changes where the randomized search spends effort.

Final 4-node configuration:

```text
trials = 20
alpha = 0.75
role-sample exponent = 0.65
role-sample multiplier = 3.0
minimum role coverage = 0.50
coverage activation threshold = 250
```

For a role candidate domain of size `D`:

```text
D < 250:  sample using the sublinear 3 * D^0.65 budget
D >= 250: sample at least max(3 * D^0.65, 0.50 * D)
```

The threshold is applied independently to every pattern role. It depends on the actual candidate-domain size, not directly on graph size.

## 3. Final result set A: original 4-node problem

These are the final headline results. The old fixed-budget adaptive version is NOT included here.

| Scale | Method | Recall | Runtime | Candidate assignments |
|---|---|---:|---:|---:|
| n <= 200 | Exact | 1.0000 | 0.050 s | 139,243 |
|  | Color-coding | 0.8491 | 0.301 s | 503,195 |
|  | **Final adaptive** | **0.9897** | **0.197 s** | **292,283** |
| n = 300 | Exact | 1.0000 | 0.531 s | 1,425,344 |
|  | Color-coding | 0.8754 | 3.126 s | 4,997,031 |
|  | **Final adaptive** | **0.9432** | **1.201 s** | **2,512,975** |
| n = 400 | Exact | 1.0000 | 1.056 s | 2,948,411 |
|  | Color-coding | 0.8458 | 6.082 s | 9,782,296 |
|  | **Final adaptive** | **0.9714** | **2.617 s** | **5,472,230** |
| n = 800 | Exact | 1.0000 | 4.468 s | 12,461,855 |
|  | Color-coding | 0.8749 | 24.918 s | 40,418,565 |
|  | **Final adaptive** | **0.9775** | **11.187 s** | **23,069,482** |

### Main 4-node conclusion

For the original 4-node pattern, **final adaptive strongly improves on randomized color-coding**, but exact pruned search remains faster when maximum recall is required.

## 4. Final result set B: controlled pattern-size scaling

We then asked a separate question:

> When does adaptive randomized search become preferable to exact search as the target pattern becomes more complex?

This experiment keeps the graph construction and all adaptive parameters constant while changing only the labeled-cycle pattern size from 4 to 7 nodes.

Common configuration:

```text
graph vertices = 844
validation seeds = 500-509
trials = 24 for every pattern size
alpha = 0.75
role-sample exponent = 0.65
role-sample multiplier = 3.0
minimum role coverage = 0.50
coverage activation threshold = 250
```

| Pattern size | Recall | Precision | Exact runtime | Adaptive runtime | Exact candidates | Adaptive candidates | Result |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 1.000 | 1.000 | **0.186 s** | 0.667 s | **687,670** | 1,774,343 | Exact faster |
| 5 | 1.000 | 1.000 | **0.388 s** | 0.895 s | **1,472,684** | 2,384,256 | Exact faster |
| 6 | 1.000 | 1.000 | **0.801 s** | 1.102 s | 3,040,816 | **2,928,923** | Adaptive uses less search work |
| 7 | **1.000** | **1.000** | 1.619 s | **1.305 s** | 6,176,445 | **3,515,458** | **Adaptive faster** |

At 7 nodes, adaptive had:

- 100% observed recall and precision across all 10 validation graphs
- 19.4% lower mean runtime than exact
- 43.1% fewer candidate assignments
- faster runtime on 10/10 validation graphs

This is a structured synthetic stress experiment. It demonstrates a real crossover regime, but it is not a claim that every 7-node graph pattern will behave this way.

## 5. Install

Python 3.10+ is recommended.

```bash
python -m pip install -r requirements.txt
```

## 6. Run the tests

```bash
python -m pytest -q
```

Expected result for this repository version:

```text
13 passed
```

## 7. Reproduce the final experiments

Run commands from the repository root.

### A. Final 4-node small/medium validation

```bash
python experiments/final_4node/run_small_medium.py
```

This reproduces the n=50/100/200 validation using both ER and BA graphs, both label profiles, three densities, and five repeats.

### B. Final 4-node transition at n=300

```bash
python experiments/final_4node/run_transition_n300.py
```

### C. Final 4-node hard validation at n=400 and n=800

```bash
python experiments/final_4node/run_large_n400_n800.py
```

### D. Controlled 4 -> 7 pattern-size scaling

```bash
python experiments/pattern_size_scaling/run.py --seed-start 500 --num-seeds 10 --trials 24
```

Runtime values can vary across machines. Recall, precision, and candidate counts are the more stable algorithmic comparisons.

## 8. Results already included

You do not need to rerun the experiments just to inspect the final numbers.

```text
experiments/final_4node/results/summary.json
experiments/final_4node/results/small_medium_raw.json
experiments/final_4node/results/n300_raw.json
experiments/final_4node/results/n400_n800_raw.json

experiments/pattern_size_scaling/summary.json
experiments/pattern_size_scaling/raw.json
```

## 9. Repository structure

```text
.
├── README.md
├── FINAL_RESULTS.md
├── requirements.txt
├── benchmark.py                    # Generic benchmark utility
├── plot_results.py                 # Plotting utility
├── adaptive_randomized_graph_matching/
│   ├── __init__.py
│   └── algorithms.py               # Exact, color-coding, adaptive algorithms
├── experiments/
│   ├── final_4node/
│   │   ├── README.md
│   │   ├── run_small_medium.py
│   │   ├── run_transition_n300.py
│   │   ├── run_large_n400_n800.py
│   │   └── results/
│   └── pattern_size_scaling/
│       ├── README.md
│       ├── run.py
│       ├── summary.json
│       └── raw.json
├── docs/
│   ├── METHODS.md
│   └── RESEARCH_STORY.md
├── tests/
│   └── test_smoke.py
└── presentation/
    └── FINAL_PRESENTATION.pptx
```

## 10. Which file should I read first?

If you are new to the project:

1. `README.md` - project overview and commands
2. `FINAL_RESULTS.md` - only the final results
3. `docs/METHODS.md` - how the algorithms work
4. `docs/RESEARCH_STORY.md` - how the project evolved and why the algorithm changed

## Important naming rule in this clean repository

There is only one method called **`final_adaptive`** in final result files.

Older names such as `adaptive_confirmed`, `adaptive_domain250`, `coverage_aware`, or `fixed multiplier-3 adaptive` are historical development labels and were intentionally removed from the final result datasets.
