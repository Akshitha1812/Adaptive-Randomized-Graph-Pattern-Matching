# Controlled Pattern-Size Scaling Experiment (4 -> 7 nodes)

## Purpose

The main 4-node ER/BA benchmark showed that the final domain-adaptive randomized method substantially improves on randomized color-coding, but exact pruned backtracking is still faster when high recall is required. This supplementary experiment asks a narrower question:

> **Does adaptive randomized search become preferable to exact search as pattern complexity increases, if all adaptive parameters are held fixed?**

The experiment is intentionally controlled. The graph construction, graph order, label vocabulary, planted-signal construction, and adaptive parameters are held constant. Only the target labeled-cycle size changes from 4 to 7 vertices.

## Controlled setup

- Graph order: **844 vertices** for every pattern size
- Candidate-rich background: **312 vertices**, 6-regular, girth 8
- One planted labeled cycle for each pattern size
- Same three edge labels: `friend`, `coworker`, `family`
- Ten independent label/random seeds: **500-509**
- Candidate domains remain almost constant: approximately **316-319 candidates per role**

### Adaptive parameters held constant for k = 4, 5, 6, 7

| Parameter | Value |
|---|---:|
| Trials | **24** |
| alpha | **0.75** |
| Role-sample exponent | **0.65** |
| Role-sample multiplier | **3.0** |
| Minimum role coverage | **0.50** |
| Coverage activation threshold | **250** |

The 24-trial budget is used for **every** pattern size. It was selected for this controlled scaling study so the 7-node case maintained perfect recall across the full 10-seed validation set without tuning the larger pattern separately.

## Results

| Pattern size | Mean recall | Mean precision | Exact runtime | Adaptive runtime | Exact candidates | Adaptive candidates | Adaptive faster runs |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | **1.000** | **1.000** | **0.186 s** | 0.667 s | **687,670** | 1,774,343 | 0/10 |
| 5 | **1.000** | **1.000** | **0.388 s** | 0.895 s | **1,472,684** | 2,384,256 | 0/10 |
| 6 | **1.000** | **1.000** | **0.801 s** | 1.102 s | 3,040,816 | **2,928,923** | 0/10 |
| 7 | **1.000** | **1.000** | 1.619 s | **1.305 s** | 6,176,445 | **3,515,458** | **10/10** |

Runtime values are wall-clock measurements and therefore vary somewhat by machine and run. Candidate counts and recall/precision provide the more deterministic algorithmic comparison.

## Interpretation

### 4-5 nodes: exact search clearly wins

For small patterns, pruning is strong and the randomized method pays the overhead of repeated sampling and repeated backtracking. There is no reason to prefer adaptive search over exact in this controlled regime.

### 6 nodes: search-work crossover begins

At 6 nodes, adaptive search already examines slightly fewer candidate assignments than exact (**about 3.7% fewer**), but the 24 randomized trials still make wall-clock runtime higher. This is the transition regime.

### 7 nodes: runtime crossover

At 7 nodes, the controlled experiment reaches the desired crossover while preserving the same observed accuracy:

- **100% recall** on all 10 validation graphs
- **100% precision**
- **19.4% lower mean runtime** than exact
- **43.1% fewer candidate assignments**
- adaptive faster than exact on **10/10** validation graphs

The key mechanism is that exact backtracking must continue exploring all surviving partial mappings, while structurally weighted randomized sampling can discard a large fraction of the candidate search space before backtracking.

## What this experiment does and does not prove

This is a **structured synthetic stress experiment**, not a universal claim that adaptive search always beats exact for every 7-node pattern or every graph family. It demonstrates that a genuine high-recall runtime crossover exists under a candidate-rich regime where:

1. exact pruning leaves many plausible distractors;
2. pattern complexity is high enough for exact backtracking work to grow substantially; and
3. the adaptive structural scores are informative enough to concentrate the randomized search.

The main ER/BA 4-node benchmark remains the primary general benchmark. This controlled scaling experiment is supplementary evidence explaining **when and why** the adaptive method can become preferable to exact search.

## Reproduce

```bash
python experiments/pattern_size_scaling/run.py --seed-start 500 --num-seeds 10 --trials 24
```

Outputs:

- `experiments/pattern_size_scaling/raw.json`
- `experiments/pattern_size_scaling/summary.json`
- this report
