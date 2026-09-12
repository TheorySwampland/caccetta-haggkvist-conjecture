"""Exact post-test trace certificate for the two saved geometry graphs.

Reads the already selected objects. It generates no geometry, coloring,
candidate, or search trajectory and imports no search helper.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
FILES = ("direction_geometry.control.graph.json", "direction_geometry.search.graph.json")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def multiply(left, right):
    n = len(left)
    result = [[0] * n for _ in range(n)]
    for i, row in enumerate(left):
        for j, value in enumerate(row):
            if value:
                for k, other in enumerate(right[j]):
                    if other:
                        result[i][k] += value * other
    return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(path):
    data = json.loads(path.read_text())
    graph = data["adjacency"]
    n = len(graph)
    require(n == 85 and data["r"] == 10, "Unexpected saved parameters")
    rows = [set(row) for row in graph]
    a = [[int(j in rows[i]) for j in range(n)] for i in range(n)]
    b = [[a[i][j] + a[j][i] for j in range(n)] for i in range(n)]
    k = [[a[i][j] - a[j][i] for j in range(n)] for i in range(n)]
    require(all(a[i][i] == 0 for i in range(n))
            and all(b[i][j] in (0, 1) for i in range(n) for j in range(n)),
            "The saved object is not a loopless orientation")
    require(all(sum(row) == 20 for row in b) and all(sum(row) == 0 for row in k),
            "Host regularity or Eulerian balance failed")
    a2, b2, k2 = multiply(a, a), multiply(b, b), multiply(k, k)
    require(all(b2[i][j] == (-2 * b[i][j] + 15 * int(i == j) + 5)
                for i in range(n) for j in range(n)), "Strong regularity identity failed")
    tr_a3 = sum(a2[i][j] * a[j][i] for i in range(n) for j in range(n))
    require(tr_a3 == 0, "A directed triangle is present")
    bk, kb = multiply(b, k), multiply(k, b)
    tr_a4 = sum(a2[i][j] * a2[j][i] for i in range(n) for j in range(n))
    tr_b4 = sum(value * value for row in b2 for value in row)
    tr_k2 = sum(k2[i][i] for i in range(n))
    tr_bk2 = sum(b[i][j] * k2[j][i] for i in range(n) for j in range(n))
    tr_b2k2 = sum(b2[i][j] * k2[j][i] for i in range(n) for j in range(n))
    tr_k4 = sum(value * value for row in k2 for value in row)
    commutator_norm2 = sum((bk[i][j] - kb[i][j]) ** 2 for i in range(n) for j in range(n))
    require((tr_b4, tr_k2, tr_bk2, tr_b2k2) == (185300, -1700, -1700, -22100),
            "Trace constants differ")
    require(16 * tr_a4 == 52700 + tr_k4 + commutator_norm2,
            "Fourth-trace certificate failed")
    # Enumerate each directed four-cycle once by its unique smallest vertex.
    cycles = 0
    for u in range(n):
        for v in graph[u]:
            if v <= u:
                continue
            for w in graph[v]:
                if w <= u or w == v:
                    continue
                for x in graph[w]:
                    if x > u and x != v and x != w and u in rows[x]:
                        cycles += 1
    require(tr_a4 == 4 * cycles, "Simple-cycle count and matrix trace differ")
    return {
        "input_sha256": digest(path), "n": n, "both_directed_degrees": 10,
        "host_degree": 20, "tr_A3": tr_a3, "tr_A4": tr_a4, "tr_B4": tr_b4,
        "tr_K2": tr_k2, "tr_BK2": tr_bk2, "tr_B2K2": tr_b2k2,
        "tr_K4": tr_k4, "commutator_norm_squared": commutator_norm2,
        "positive_constant": 52700, "identity_left": 16 * tr_a4,
        "identity_right": 52700 + tr_k4 + commutator_norm2,
        "directed_four_cycle_count": cycles,
        "four_cycle_count_independently_enumerated": True,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    started = perf_counter()
    graphs = {name: inspect(HERE / name) for name in FILES}
    result = {"schema_version": 1, "status": "verified", "graphs": graphs,
              "source_sha256": {Path(__file__).name: digest(Path(__file__))},
              "elapsed_seconds": perf_counter() - started,
              "scope": "Post-test exact arithmetic on two saved graphs; universal theorem requires the separate symbolic proof; no new graph or search."}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({name: {"tr_A4": item["tr_A4"], "four_cycles": item["directed_four_cycle_count"]}
                      for name, item in graphs.items()}))


if __name__ == "__main__":
    main()
