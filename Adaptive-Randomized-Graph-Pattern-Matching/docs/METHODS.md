# Methods

## Problem

Given a large undirected graph with labeled edges, find every set of graph vertices that satisfies a small labeled target pattern. Matching is non-induced: all required labeled edges must exist, but extra edges are allowed.

## Shared safe pruning

All methods first construct candidate domains for each pattern role. A graph vertex is removed from a role domain if it cannot satisfy necessary degree or incident-label requirements. This pruning is deterministic and does not reduce recall.

## Exact search

The exact method performs complete backtracking over the safe candidate domains. It uses a constrained search order and checks required labeled edges as soon as both endpoints are assigned. It is the ground-truth method.

## Randomized color-coding

Each trial randomly assigns one of `k` colors to every graph vertex, where `k` is the pattern size. Search is restricted to colorful embeddings containing `k` distinct colors. Multiple independent trials improve recall.

## Final adaptive randomized search

The adaptive method scores candidates separately for each pattern role using local structural evidence:

- required edge-label counts;
- graph degree relative to the pattern role;
- logarithmic compression so hubs do not dominate completely.

Candidates are then sampled using weighted randomness without replacement. The `alpha` parameter mixes structural exploitation with a uniform baseline.

The final 4-node configuration uses:

```text
trials = 20
alpha = 0.75
exponent = 0.65
multiplier = 3.0
minimum coverage = 0.50
coverage activation threshold = 250
```

For candidate-domain size `D`:

```text
D < 250:  use the sublinear budget 3 * D^0.65
D >= 250: enforce at least 50% role-domain coverage
```

Randomization changes which candidates are searched. It does not weaken structural verification. That is why precision remains 1.0 in the reported experiments.

## Metrics

- **Recall**: fraction of exact ground-truth matches recovered.
- **Precision**: fraction of reported matches that are true exact matches.
- **Runtime**: wall-clock search time measured with `time.perf_counter()`.
- **Candidate assignments**: attempted pattern-role to graph-vertex assignments during backtracking.

Runtime varies by machine. Recall, precision, and candidate counts are more stable algorithmic comparisons.
