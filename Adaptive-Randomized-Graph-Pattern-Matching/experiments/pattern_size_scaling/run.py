"""Controlled 4-7 node pattern-size scaling experiment.

Purpose: isolate when adaptive randomized search becomes competitive with exact
backtracking as pattern size grows. The same high-girth candidate-rich background,
label vocabulary, planted-signal construction, graph order, and adaptive parameters
are used for k=4,5,6,7. Only the labeled cycle pattern size changes.

The background is the incidence graph of the symplectic generalized quadrangle
W(3,5): 312 vertices, 6-regular, girth 8. Therefore it contains no cycles of
length 4-7. Each background vertex receives exactly two incident edges of each
label, so all background vertices pass the cheap local candidate tests. A single
true k-cycle is planted and given stronger local label evidence via degree-1
support leaves. Graphs are padded with isolated vertices to a common 844 vertices;
these isolates cannot enter candidate domains.
"""
from __future__ import annotations
import argparse, itertools, json, random, statistics, sys, time
from pathlib import Path
import networkx as nx

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from adaptive_randomized_graph_matching.algorithms import (
    _candidate_domains,
    adaptive_randomized_search,
    build_pattern,
    evaluate_match_quality,
    exact_pattern_search_with_stats,
)

LABELS = ("friend", "coworker", "family")
PATTERN_LABELS = {
    4: ["friend", "coworker", "family", "coworker"],
    5: ["friend", "coworker", "family", "friend", "coworker"],
    6: ["friend", "coworker", "family", "friend", "coworker", "family"],
    7: ["friend", "coworker", "family", "friend", "coworker", "family", "coworker"],
}


def _normalize_projective(v, q):
    v = tuple(x % q for x in v)
    for x in v:
        if x:
            inv = pow(x, -1, q)
            return tuple((y * inv) % q for y in v)
    raise ValueError("zero vector has no projective representative")


def _symplectic(u, v, q):
    return (u[0] * v[2] + u[1] * v[3] - u[2] * v[0] - u[3] * v[1]) % q


def build_high_girth_background(q: int = 5) -> nx.Graph:
    points = sorted(
        {
            _normalize_projective(v, q)
            for v in itertools.product(range(q), repeat=4)
            if any(v)
        }
    )
    point_index = {p: i for i, p in enumerate(points)}
    lines = set()
    for i, u in enumerate(points):
        for v in points[i + 1 :]:
            if _symplectic(u, v, q) != 0:
                continue
            span = set()
            for a in range(q):
                for b in range(q):
                    if a == 0 and b == 0:
                        continue
                    w = tuple((a * u[j] + b * v[j]) % q for j in range(4))
                    span.add(_normalize_projective(w, q))
            if len(span) == q + 1:
                lines.add(tuple(sorted(span)))

    lines = sorted(lines)
    graph = nx.Graph()
    n_points = len(points)
    graph.add_nodes_from(range(n_points), bipartite=0)
    graph.add_nodes_from(range(n_points, n_points + len(lines)), bipartite=1)
    for j, line in enumerate(lines):
        line_vertex = n_points + j
        for p in line:
            graph.add_edge(point_index[p], line_vertex)
    return graph


def label_background(base: nx.Graph, seed: int) -> nx.Graph:
    rng = random.Random(seed)
    graph = base.copy()
    work = base.copy()
    left = {n for n, data in work.nodes(data=True) if data["bipartite"] == 0}
    matchings = []
    while work.number_of_edges():
        matching = nx.algorithms.bipartite.maximum_matching(work, top_nodes=left)
        edges = [(u, matching[u]) for u in left]
        if len(edges) != len(left):
            raise RuntimeError("regular bipartite decomposition failed")
        matchings.append(edges)
        work.remove_edges_from(edges)

    matching_order = list(range(len(matchings)))
    rng.shuffle(matching_order)
    labels = ["friend", "friend", "coworker", "coworker", "family", "family"]
    rng.shuffle(labels)
    for position, matching_index in enumerate(matching_order):
        label = labels[position]
        for u, v in matchings[matching_index]:
            graph[u][v]["label"] = label
    return graph


def build_cycle_pattern(k: int):
    labels = PATTERN_LABELS[k]
    return build_pattern(k, [(i, (i + 1) % k, labels[i]) for i in range(k)])


def generate_graph(base: nx.Graph, k: int, seed: int, support_per_label: int = 25, total_vertices: int = 844):
    graph = label_background(base, seed)
    pattern = build_cycle_pattern(k)
    next_vertex = max(graph.nodes()) + 1
    cycle_vertices = list(range(next_vertex, next_vertex + k))
    next_vertex += k
    graph.add_nodes_from(cycle_vertices)
    for u, v, label in pattern.edges:
        graph.add_edge(cycle_vertices[u], cycle_vertices[v], label=label)

    # Equal structural signal for every planted pattern vertex and every role label.
    for cycle_vertex in cycle_vertices:
        for label in LABELS:
            for _ in range(support_per_label):
                graph.add_edge(cycle_vertex, next_vertex, label=label)
                next_vertex += 1

    # Equalize graph order across k. Isolates fail the degree filter and never enter domains.
    while next_vertex < total_vertices:
        graph.add_node(next_vertex)
        next_vertex += 1
    if graph.number_of_nodes() != total_vertices:
        raise ValueError("total_vertices is too small for this configuration")
    return graph, pattern, tuple(sorted(cycle_vertices))


def run_experiment(seeds, output_dir: Path, trials: int = 24):
    base = build_high_girth_background(5)
    if base.number_of_nodes() != 312 or set(dict(base.degree()).values()) != {6} or nx.girth(base) != 8:
        raise RuntimeError("unexpected background construction")

    rows = []
    for k in (4, 5, 6, 7):
        for seed in seeds:
            graph, pattern, planted = generate_graph(base, k, seed)
            domains = _candidate_domains(graph, pattern)

            start = time.perf_counter()
            exact_matches, exact_stats = exact_pattern_search_with_stats(graph, pattern)
            exact_time = time.perf_counter() - start

            start = time.perf_counter()
            adaptive = adaptive_randomized_search(
                graph,
                pattern,
                trials=trials,
                random_seed=9000 + seed,
                alpha=0.75,
                role_sample_exponent=0.65,
                role_sample_multiplier=3.0,
                min_role_coverage=0.50,
                coverage_activation_threshold=250,
            )
            adaptive_time = time.perf_counter() - start

            quality = evaluate_match_quality(exact_matches, adaptive["matches"])
            planted_quality = evaluate_match_quality([planted], adaptive["matches"])
            rows.append({
                "pattern_size": k,
                "seed": seed,
                "graph_vertices": graph.number_of_nodes(),
                "graph_edges": graph.number_of_edges(),
                "candidate_domain_sizes": [len(domains[p]) for p in pattern.vertices],
                "exact_matches": len(exact_matches),
                "adaptive_matches": len(adaptive["matches"]),
                "recall": quality["recall"],
                "precision": quality["precision"],
                "planted_recall": planted_quality["recall"],
                "exact_runtime_seconds": exact_time,
                "adaptive_runtime_seconds": adaptive_time,
                "exact_candidates_examined": exact_stats["candidates_examined"],
                "adaptive_candidates_examined": adaptive["candidates_examined"],
                "adaptive_faster": adaptive_time < exact_time,
            })

    summaries = []
    for k in (4, 5, 6, 7):
        group = [r for r in rows if r["pattern_size"] == k]
        exact_time = statistics.mean(r["exact_runtime_seconds"] for r in group)
        adaptive_time = statistics.mean(r["adaptive_runtime_seconds"] for r in group)
        exact_candidates = statistics.mean(r["exact_candidates_examined"] for r in group)
        adaptive_candidates = statistics.mean(r["adaptive_candidates_examined"] for r in group)
        summaries.append({
            "pattern_size": k,
            "validation_graphs": len(group),
            "mean_recall": statistics.mean(r["recall"] for r in group),
            "minimum_recall": min(r["recall"] for r in group),
            "mean_precision": statistics.mean(r["precision"] for r in group),
            "perfect_recall_graphs": sum(r["recall"] == 1.0 for r in group),
            "adaptive_faster_graphs": sum(r["adaptive_faster"] for r in group),
            "mean_exact_runtime_seconds": exact_time,
            "mean_adaptive_runtime_seconds": adaptive_time,
            "runtime_change_percent_adaptive_vs_exact": 100.0 * (adaptive_time / exact_time - 1.0),
            "mean_exact_candidates_examined": exact_candidates,
            "mean_adaptive_candidates_examined": adaptive_candidates,
            "candidate_change_percent_adaptive_vs_exact": 100.0 * (adaptive_candidates / exact_candidates - 1.0),
            "candidate_domain_size_range": [
                min(min(r["candidate_domain_sizes"]) for r in group),
                max(max(r["candidate_domain_sizes"]) for r in group),
            ],
        })

    payload = {
        "experiment": "controlled pattern-size scaling, k=4..7",
        "seeds": list(seeds),
        "common_configuration": {
            "graph_vertices": 844,
            "background_vertices": 312,
            "background_degree": 6,
            "background_girth": 8,
            "support_per_label_per_planted_vertex": 25,
            "adaptive_trials": trials,
            "alpha": 0.75,
            "role_sample_exponent": 0.65,
            "role_sample_multiplier": 3.0,
            "min_role_coverage": 0.50,
            "coverage_activation_threshold": 250,
        },
        "summary_by_pattern_size": summaries,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "raw.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    (output_dir / "summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-start", type=int, default=500)
    parser.add_argument("--num-seeds", type=int, default=10)
    parser.add_argument("--trials", type=int, default=24)
    parser.add_argument("--output-dir", type=Path, default=Path("experiments/pattern_size_scaling"))
    args = parser.parse_args()
    payload = run_experiment(range(args.seed_start, args.seed_start + args.num_seeds), args.output_dir, trials=args.trials)
    print(json.dumps(payload, indent=2))

if __name__ == "__main__":
    main()
