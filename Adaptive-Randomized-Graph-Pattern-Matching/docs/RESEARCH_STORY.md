# Research Story

This file explains how the final method was reached. It is intentionally separate from `FINAL_RESULTS.md` so intermediate results are not mistaken for final performance.

## Step 1: Original adaptive method

The initial role-aware randomized sampler improved overall recall and cost relative to color-coding, but detailed n=200 analysis showed that it still lost recall in several conditions.

## Step 2: Increase sampling breadth

Parameter studies showed that sampling breadth was the main issue. Increasing the role-sample multiplier from 2.5 to 3.0 improved fresh n<=200 recall to about 98.97%.

## Step 3: Large-domain failure

The fixed budget `3 * D^0.65` samples a decreasing fraction of a role domain as `D` grows. At n=800, one intermediate fixed-budget version became faster than exact but its recall dropped to about 44.5%.

**This 44.5% result is an INTERMEDIATE FAILED VERSION, not the final adaptive result.**

It was useful because it revealed why the apparent speedup was misleading: the algorithm was simply searching too little of the candidate space.

## Step 4: Domain-adaptive coverage

The final method keeps the efficient sublinear budget for small role domains, but once a role domain reaches 250 candidates it guarantees at least 50% coverage.

This restored high recall in the large-domain tests:

- n=300: 94.32%
- n=400: 97.14%
- n=800: 97.75%

For the original 4-node pattern, exact search remained faster.

## Step 5: Ask when adaptive can beat exact

Because the 4-node pattern is small and easy to prune, a separate controlled pattern-size study increased the target pattern from 4 to 7 nodes while keeping the graph design and all adaptive parameters constant.

The crossover emerged gradually:

- 4 nodes: exact clearly faster
- 5 nodes: exact faster
- 6 nodes: adaptive begins using fewer candidate assignments
- 7 nodes: adaptive is faster with 100% observed recall and precision

At 7 nodes in this controlled stress regime, adaptive used 43.1% fewer candidate assignments and 19.4% less runtime than exact across the 10-seed validation set.

## Final research message

The project does not claim that adaptive search universally beats exact search. It shows two defensible findings:

1. Structure-guided randomized sampling is substantially better than uninformed color-coding for the original 4-node problem.
2. As pattern complexity grows, there are regimes where the reduction in search work becomes large enough for adaptive randomized search to overtake exact backtracking without losing observed accuracy.
