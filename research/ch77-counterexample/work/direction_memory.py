"""One exact edge-memory control and an algebraic full-window parameter gate."""

import argparse
from collections import deque
from fractions import Fraction
import hashlib
import json
from math import factorial
from pathlib import Path


def girth(adjacency):
    answer = None
    for root in range(len(adjacency)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if v == root:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def audit():
    base = [[1, 2], [2, 3], [3], [0]]
    arcs = [(u, v) for u, row in enumerate(base) for v in row]
    line = [[j for j, (tail, _) in enumerate(arcs) if tail == v] for _, v in arcs]
    indegree = [sum(v in row for row in base) for v in range(len(base))]
    primal = [Fraction(1, len(base[u])) for u, _ in arcs]
    dual = [Fraction(1, indegree[v]) for _, v in arcs]
    assert all(x > 0 for x in primal + dual)
    assert all(sum(primal[v] for v in row) == 1 for row in line)
    assert all(sum(dual[u] for u, row in enumerate(line) if v in row) == 1 for v in range(len(line)))
    assert sum(primal) == sum(dual) == len(base) == 4
    assert girth(base) == girth(line) == 3
    assert all(u not in row and len(row) == len(set(row)) for u, row in enumerate(line))
    cycle = [1, 4, 5, 1]
    assert all(v in line[u] for u, v in zip(cycle, cycle[1:]))
    alphabet, memory = 18, 11
    states = factorial(alphabet) // factorial(alphabet - memory)
    degree = alphabet - memory
    covering = Fraction(states, degree)
    assert degree == 7 and covering > memory
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "edge_memory_control": {
            "base_adjacency": base,
            "arc_states": arcs,
            "line_adjacency": line,
            "primal": list(map(str, primal)),
            "dual": list(map(str, dual)),
            "covering_optimum": "4",
            "base_and_line_girth": 3,
            "line_cycle": cycle,
            "is_counterexample": False,
        },
        "full_window_parameter_gate": {
            "alphabet_size": alphabet, "window_length": memory,
            "state_count": states, "outdegree": degree,
            "girth": memory + 1, "exact_covering_optimum": str(covering),
            "required_covering_upper_bound": memory,
            "passes_counterexample_gate": False,
            "graph_materialized": False,
        },
        "solver_calls": 0, "parameter_searches": 0,
        "scope": "One explicit line-graph control and exact formulas; no general finite-state exclusion.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
