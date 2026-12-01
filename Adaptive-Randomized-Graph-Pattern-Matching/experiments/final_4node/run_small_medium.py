from __future__ import annotations

import argparse
import json
import statistics
import time
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search,
    build_pattern,
    evaluate_match_quality,
    exact_pattern_search_with_stats,
    generate_graph_with_pattern,
    randomized_color_coding_search,
)

LABEL_PROFILES = {
    "friend_heavy": {"friend": 0.50, "coworker": 0.30, "family": 0.20},
    "balanced": {"friend": 1 / 3, "coworker": 1 / 3, "family": 1 / 3},
}
PATTERN = build_pattern(
    4,
    [(0, 1, "friend"), (1, 2, "coworker"), (2, 3, "friend"), (0, 3, "family")],
)


def timed(fn):
    start = time.perf_counter()
    result = fn()
    return result, time.perf_counter() - start


def main():
    parser = argparse.ArgumentParser(description="Final 4-node validation for n=50,100,200.")
    parser.add_argument("--seed", type=int, default=40402402)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--output-dir", type=Path, default=Path("experiments/final_4node/results/reproduced_small_medium"))
    args = parser.parse_args()

    rows = []
    for model in ("erdos_renyi", "barabasi_albert"):
        for profile, label_dist in LABEL_PROFILES.items():
            for n in (50, 100, 200):
                for p in (0.02, 0.04, 0.06):
                    for repeat in range(args.repeats):
                        seed = args.seed + repeat * 100_003 + n * 101 + int(p * 10_000) + sum(ord(c) for c in model + profile)
                        graph, planted = generate_graph_with_pattern(n, PATTERN, p, label_dist, seed, 3, model)

                        (exact_matches, exact_stats), exact_time = timed(lambda: exact_pattern_search_with_stats(graph, PATTERN))
                        planted_set = {tuple(sorted(m)) for m in planted}
                        if not planted_set.issubset({tuple(sorted(m)) for m in exact_matches}):
                            raise AssertionError(f"Exact search missed a planted pattern for seed={seed}")

                        color, color_time = timed(lambda: randomized_color_coding_search(graph, PATTERN, trials=20, random_seed=seed))
                        final_adaptive, adaptive_time = timed(
                            lambda: adaptive_randomized_search(
                                graph,
                                PATTERN,
                                trials=20,
                                random_seed=seed,
                                alpha=0.75,
                                role_sample_exponent=0.65,
                                role_sample_multiplier=3.0,
                                min_role_coverage=0.50,
                                coverage_activation_threshold=250,
                            )
                        )

                        methods = [
                            ("exact", {"matches": exact_matches, **exact_stats}, exact_time),
                            ("color_coding", color, color_time),
                            ("final_adaptive", final_adaptive, adaptive_time),
                        ]
                        for method, result, elapsed in methods:
                            quality = evaluate_match_quality(exact_matches, result["matches"])
                            rows.append(
                                {
                                    "graph_model": model,
                                    "label_profile": profile,
                                    "graph_size": n,
                                    "edge_probability": p,
                                    "repeat": repeat,
                                    "seed": seed,
                                    "method": method,
                                    "recall": quality["recall"],
                                    "precision": quality["precision"],
                                    "runtime_seconds": elapsed,
                                    "candidates_examined": result["candidates_examined"],
                                }
                            )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "raw.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

    summary = []
    for method in ("exact", "color_coding", "final_adaptive"):
        group = [r for r in rows if r["method"] == method]
        summary.append(
            {
                "method": method,
                "runs": len(group),
                "mean_recall": statistics.fmean(r["recall"] for r in group),
                "mean_precision": statistics.fmean(r["precision"] for r in group),
                "mean_runtime_seconds": statistics.fmean(r["runtime_seconds"] for r in group),
                "mean_candidates_examined": statistics.fmean(r["candidates_examined"] for r in group),
            }
        )
    (args.output_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
