"""Independent fixtures for the actual C++ graph acceptance predicates."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess

from verify import GraphValidationError, canonical_adjacency_sha256, verify_graph_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base = [[(u + step) % 78 for step in range(1, 8)] for u in range(78)]
    permutation = list(range(78))
    permutation[0], permutation[1] = permutation[1], permutation[0]
    swapped = [[] for _ in base]
    for u, row in enumerate(base):
        swapped[permutation[u]] = [permutation[v] for v in row]
    padded77 = [[(u + step) % 77 for step in range(1, 8)] for u in range(77)] + [list(range(7))]
    boundary = [row[:] for row in base]
    boundary[0][-1] = 8
    digon = [row[:] for row in base]
    digon[1][-1] = 0
    loop = [row[:] for row in base]
    loop[0][-1] = 0
    fixtures = [("seed", base), ("transposition", swapped), ("padded77", padded77),
                ("boundary_11_cycle", boundary), ("digon", digon), ("loop", loop)]
    generator = random.Random(772002)
    for amount in (2, 3, 7, 14, 21, 28):
        for repetition in range(4):
            graph = [row[:] for row in base]
            for u in generator.sample(range(78), amount):
                target = generator.choice([v for v in range(78) if v != u and v not in graph[u]])
                graph[u][generator.randrange(7)] = target
            fixtures.append((f"random_{amount}_{repetition}", graph))
    payload = str(len(fixtures)) + "\n" + "\n".join(
        " ".join(map(str, row)) for _, graph in fixtures for row in graph) + "\n"
    process = subprocess.run([str(args.executable.resolve())], input=payload, text=True,
                             capture_output=True, check=True)
    observations = [json.loads(line) for line in process.stdout.splitlines()]
    assert len(observations) == len(fixtures)
    checked = []
    for index, ((name, graph), observation) in enumerate(zip(fixtures, observations)):
        assert observation["fixture"] == index
        try:
            report = verify_graph_data({"n": 78, "r": 7, "adjacency": graph})
        except GraphValidationError:
            assert name == "loop" and not observation["strict"] and observation["short_cycle"]
            report = None
        else:
            assert observation["strict"] and report["algorithms_agree"]
            assert observation["short_cycle"] == (report["bfs_girth"] <= 11)
            if observation["recognized_circulant"]:
                assert report["bfs_girth"] == 12
        arcs = observation["cycle_arc"]
        if arcs:
            assert 1 <= len(arcs) <= 11
            assert all(v in graph[u] for u, v in arcs)
            assert len({u for u, _ in arcs}) == len(arcs)
            assert {u for u, _ in arcs} == {v for _, v in arcs}
        checked.append({"name": name, "adjacency_sha256": canonical_adjacency_sha256(graph),
                        "compiled_result": observation,
                        "independent_girth": None if report is None else report["bfs_girth"]})
    root = Path(__file__).parent
    result = {"verified": True, "fixture_count": len(fixtures), "fixture": checked,
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "search_source_sha256": hashlib.sha256((root / "regular_heuristic.cpp").read_bytes()).hexdigest(),
              "driver_source_sha256": hashlib.sha256((root / "regular_heuristic_check.cpp").read_bytes()).hexdigest(),
              "scope": "Semantic fixtures for the actual C++ acceptance predicates, not an exhaustive graph search."}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "fixture_count": len(fixtures)}, sort_keys=True))


if __name__ == "__main__":
    main()
