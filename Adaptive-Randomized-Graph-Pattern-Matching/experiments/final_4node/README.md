# Final 4-node experiment

This folder contains only the final 4-node evaluation. Historical adaptive variants are not included in the final result files.

## Final method name

`final_adaptive`

Configuration:

```text
trials=20
alpha=0.75
role_sample_exponent=0.65
role_sample_multiplier=3.0
min_role_coverage=0.50
coverage_activation_threshold=250
```

## Reproduce

From the repository root:

```bash
python experiments/final_4node/run_small_medium.py
python experiments/final_4node/run_transition_n300.py
python experiments/final_4node/run_large_n400_n800.py
```

## Included result files

- `results/summary.json`: headline final table across n<=200, 300, 400, 800
- `results/small_medium_raw.json`: final-method rows for the n<=200 validation
- `results/n300_raw.json`: final-method rows for the n=300 transition validation
- `results/n400_n800_raw.json`: final-method rows for the hard n=400/800 validation

Runtime can vary by machine. Candidate counts and recall/precision are the more stable comparisons.
