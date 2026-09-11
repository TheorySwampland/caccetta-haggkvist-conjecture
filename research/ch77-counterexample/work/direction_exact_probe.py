"""No-solver scope diagnostic for unrestricted short-girth exact search."""

from itertools import combinations, product
import json
from pathlib import Path
import time

from sat_search import Encoding, sha256
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify import verify_graph_data


class ShortGirthEncoding(Encoding):
    """Unrestricted exact rows; direct triangles or an exact-two-step relation."""

    def __init__(self, n, degree, bound):
        if bound not in (3, 4):
            raise ValueError("this diagnostic covers forbidden lengths through three or four")
        super().__init__(n, degree, bound, "cuts")
        self.square = {pair: self.fresh() for pair in self.edges} if bound == 4 else {}

    def girth_clauses(self):
        if self.bound == 3:
            for u, v, w in combinations(range(self.n), 3):
                yield (-self.edges[u, v], -self.edges[v, w], -self.edges[w, u])
                yield (-self.edges[u, w], -self.edges[w, v], -self.edges[v, u])
        else:
            for (u, v), z in self.square.items():
                for w in range(self.n):
                    if w not in (u, v):
                        yield (-self.edges[u, w], -self.edges[w, v], z)
                yield (-z, -self.edges[v, u])
            for u in range(self.n):
                for v in range(u + 1, self.n):
                    yield (-self.square[u, v], -self.square[v, u])

    def clauses(self):
        yield from super().clauses()
        yield from self.girth_clauses()

    def actual_assignment(self, graph):
        values = {x: v in graph[u] for (u, v), x in self.edges.items()}
        def truth(x):
            if type(x) is bool:
                return x
            return values[abs(x)] == (x > 0)
        for z, a, b, x in self.counter:
            values[z] = truth(a) or (truth(b) and truth(x))
        for (u, v), x in self.square.items():
            values[x] = any(v in graph[w] for w in graph[u])
        return values


def satisfies(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def layered_nonregular_control():
    """Five layers of sizes 8,8,8,8,9, with exact outdegree eight."""
    layers = [list(range(8 * i, 8 * (i + 1))) for i in range(4)] + [list(range(32, 41))]
    graph = [[] for _ in range(41)]
    for i, layer in enumerate(layers):
        following = layers[(i + 1) % 5]
        for j, u in enumerate(layer):
            graph[u] = [v for h, v in enumerate(following) if len(following) == 8 or h != j]
    assert all(len(row) == 8 for row in graph)
    return graph


def run():
    started = time.monotonic()
    cases = {}
    for degree in range(4):
        for bound in (3, 4):
            encoding = ShortGirthEncoding(4, degree, bound)
            cases[degree, bound] = encoding, list(encoding.clauses())
    pairs = list(combinations(range(4), 2))
    configurations = 0
    for state in product(range(3), repeat=6):
        graph = [[] for _ in range(4)]
        for value, (u, v) in zip(state, pairs):
            if value == 1:
                graph[u].append(v)
            elif value == 2:
                graph[v].append(u)
        for (degree, bound), (encoding, clauses) in cases.items():
            edge_values = {x: v in graph[u] for (u, v), x in encoding.edges.items()}
            expected = all(len(row) == degree for row in graph) and not has_cycle_by_permutation(graph, bound)
            assert unit_consistent(clauses, edge_values) == expected
            assert satisfies(clauses, encoding.actual_assignment(graph)) == expected
            configurations += 1
    models = []
    for n, degree, bound in ((21, 7, 3), (24, 8, 3), (28, 7, 4), (32, 8, 4)):
        encoding = ShortGirthEncoding(n, degree, bound)
        models.append({"n": n, "degree": degree, "forbidden_bound": bound,
                       "variables": encoding.variables, "edge_variables": len(encoding.edges),
                       "two_step_variables": len(encoding.square),
                       "counter_variables": len(encoding.counter),
                       "clauses": sum(1 for _ in encoding.clauses())})
    controls = []
    for n, degree, bound in ((21, 7, 3), (22, 7, 3), (24, 8, 3), (25, 8, 3),
                             (32, 8, 4), (33, 8, 4), (41, 8, 4)):
        graph = (layered_nonregular_control() if n == 41 else
                 [[(u + step) % n for step in range(1, degree + 1)] for u in range(n)])
        encoding = ShortGirthEncoding(n, degree, bound)
        accepted = satisfies(encoding.clauses(), encoding.actual_assignment(graph))
        verified = verify_graph_data({"n": n, "r": degree, "adjacency": graph})
        assert verified["algorithms_agree"]
        assert accepted == (verified["bfs_girth"] > bound)
        assert accepted == (n in (22, 25, 33, 41))
        indegree = [sum(v in row for row in graph) for v in range(n)]
        if n == 41:
            assert set(indegree) == {7, 8, 9}
        controls.append({"n": n, "degree": degree, "forbidden_bound": bound,
                         "cnf_actual_extension_accepted": accepted,
                         "adjacency": graph, "indegree": indegree, "verification": verified})
    report = {"status": "no_solver_diagnostic_passed", "sat_solver_invoked": False,
              "small_oriented_graphs": 729, "fixed_assignment_configurations": configurations,
              "models": models, "controls": controls,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("direction_exact_probe.py", "sat_search.py", "test_sat_search.py", "verify.py")},
              "elapsed_seconds": round(time.monotonic() - started, 6)}
    Path(__file__).with_name("direction_exact_probe_result.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("controls", "source_sha256")}, indent=2))


if __name__ == "__main__":
    run()
