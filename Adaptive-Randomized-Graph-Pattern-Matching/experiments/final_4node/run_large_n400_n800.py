from __future__ import annotations

import argparse
import json
import random
import statistics
import time
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import networkx as nx

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search,
    build_pattern,
    evaluate_match_quality,
    exact_pattern_search_with_stats,
    randomized_color_coding_search,
    sample_label,
)

PATTERN = build_pattern(4, [(0, 1, "friend"), (1, 2, "coworker"), (2, 3, "friend"), (0, 3, "family")])
LABEL_DIST = {"friend": 1 / 3, "coworker": 1 / 3, "family": 1 / 3}
CASES = (("erdos_renyi", 12), ("barabasi_albert", 8), ("barabasi_albert", 12))


def timed(fn):
    start = time.perf_counter()
    result = fn()
    return result, time.perf_counter() - start


def make_graph(model, n, degree, seed):
    if model == "erdos_renyi":
        graph = nx.gnp_random_graph(n, degree / (n - 1), seed=seed)
    else:
        graph = nx.barabasi_albert_graph(n, max(1, round(degree / 2)), seed=seed)
    graph = nx.Graph(graph)
    graph.add_nodes_from(range(n))
    rng = random.Random(seed)
    for u, v in graph.edges():
        graph[u][v]["label"] = sample_label(LABEL_DIST, rng)
    nodes = list(graph.nodes())
    rng.shuffle(nodes)
    planted = []
    for i in range(3):
        embedding = tuple(nodes[i * 4 : (i + 1) * 4])
        planted.append(tuple(sorted(embedding)))
        for u, v, label in PATTERN.edges:
            graph.add_edge(embedding[u], embedding[v], label=label)
    return graph, set(planted)


def main():
    parser = argparse.ArgumentParser(description="Final hard validation at n=400 and n=800.")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--base-seed", type=int, default=939393)
    parser.add_argument("--output-dir", type=Path, default=Path("experiments/final_4node/results/reproduced_n400_n800"))
    args = parser.parse_args()

    rows = []
    for model, degree in CASES:
        for n in (400, 800):
            for repeat in range(args.repeats):
                seed = args.base_seed + repeat * 100_003 + n * 101 + degree * 1000 + sum(map(ord, model))
                graph, planted = make_graph(model, n, degree, seed)
                (exact_matches, exact_stats), exact_time = timed(lambda: exact_pattern_search_with_stats(graph, PATTERN))
                if not planted.issubset(set(exact_matches)):
                    raise AssertionError(f"Exact search missed a planted pattern for seed={seed}")
                color, color_time = timed(lambda: randomized_color_coding_search(graph, PATTERN, 20, seed))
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

                for method, result, elapsed in [
                    ("exact", {"matches": exact_matches, **exact_stats}, exact_time),
                    ("color_coding", color, color_time),
                    ("final_adaptive", final_adaptive, adaptive_time),
                ]:
                    quality = evaluate_match_quality(exact_matches, result["matches"])
                    rows.append(
                        {
                            "graph_model": model,
                            "target_average_degree": degree,
                            "n": n,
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
    for n in (400, 800):
        for method in ("exact", "color_coding", "final_adaptive"):
            group = [r for r in rows if r["n"] == n and r["method"] == method]
            summary.append(
                {
                    "n": n,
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
