"""Exact universal transversals of the frozen two-weight row domains."""

from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import time


HERE = Path(__file__).resolve().parent


def transversal(a, b, types):
    """Largest omitted class rectangle containing no available row type."""
    if not types or any(u < 0 or u > a or v < 0 or v > b or u + v == 0 for u, v in types):
        raise ValueError("Expected nonempty types of nonempty rows within the class bounds")
    frontier = []
    for omitted_low in range(a + 1):
        constraints = [(v - 1, u, v) for u, v in types if u <= omitted_low]
        maximum_high = min([b] + [item[0] for item in constraints])
        frontier.append(maximum_high)
    maximum_omitted = max(u + v for u, v in enumerate(frontier) if v >= 0)
    size = a + b - maximum_omitted
    compositions = sorted([a - u, b - v] for u, v in enumerate(frontier)
                          if v >= 0 and u + v == maximum_omitted)
    assert all(all(u > a - s or v > b - t for u, v in types) for s, t in compositions)
    # Independent full class-count characterization, without any row subsets.
    direct = [(s + t, s, t) for s in range(a + 1) for t in range(b + 1)
              if all(u > a - s or v > b - t for u, v in types)]
    assert min(item[0] for item in direct) == size
    assert sorted([s, t] for length, s, t in direct if length == size) == compositions
    first_low, first_high = compositions[0]
    return {"minimum": size, "minimum_class_compositions": compositions,
            "canonical_transversal": list(range(first_low)) + list(range(a, a + first_high)),
            "maximum_omitted_high_by_omitted_low": frontier}


def controls():
    # Only this small hypergraph calibration enumerates column subsets.
    a = b = 2
    types = [(u, v) for u in range(3) for v in range(3) if u + v]
    checks = 0
    for family in range(1, 1 << len(types)):
        selected = [types[j] for j in range(len(types)) if family >> j & 1]
        rows = [mask for mask in range(1, 16)
                if ((mask & 3).bit_count(), (mask >> 2).bit_count()) in selected]
        hits = [mask for mask in range(16) if all(mask & row for row in rows)]
        minimum = min(mask.bit_count() for mask in hits)
        compositions = sorted({((mask & 3).bit_count(), (mask >> 2).bit_count())
                               for mask in hits if mask.bit_count() == minimum})
        answer = transversal(a, b, selected)
        assert answer["minimum"] == minimum
        assert answer["minimum_class_compositions"] == [list(pair) for pair in compositions]
        checks += 1
    singleton = transversal(2, 2, [(1, 0), (0, 1)])
    assert singleton["minimum"] == 4
    graph = [[1], [2], [3], [0]]
    assert all(len(row) == 1 and row[0] == (u + 1) % 4 for u, row in enumerate(graph))
    paired = transversal(2, 2, [(1, 1)])
    assert paired["minimum"] == 2
    return {"explicit_four_column_hypergraph_families": checks,
            "transversal_masks_per_family": 16,
            "girth_four_positive_control": {"adjacency": graph, "types": [[1, 0], [0, 1]],
                                              "transversal": singleton},
            "two_column_transversal_control": {"types": [[1, 1]], "transversal": paired}}


def run():
    started = time.monotonic()
    source = json.loads((HERE / "direction_core_search.json").read_text())
    assert len(source["surviving_spectra"]) == 336
    for name, digest in source["source_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
    hist = Counter()
    products = Counter()
    by_order = {}
    records = []
    for index, spectrum in enumerate(source["surviving_spectra"]):
        a, b = spectrum["low_multiplicity"], spectrum["high_multiplicity"]
        assert a + b == spectrum["n"]
        types = [tuple(pair) for pair in spectrum["tight_row_types"]]
        assert all(1 <= u + v <= a + b - 3 for u, v in types)
        answer = transversal(a, b, types)
        size = answer["minimum"]
        product = spectrum["labeled_row_choice_product"]
        hist[size] += 1
        products[size] += product
        by_order.setdefault(spectrum["n"], Counter())[size] += 1
        records.append({"frozen_spectrum_index": index, "spectrum": spectrum,
                        "transversal": answer, "excluded_by_transversal": size <= 3,
                        "forced_four_cycle": size == 4})
    before = source["next_full_labeled_row_assignment_domain"]["sum_of_products"]
    rejected = sum(value for size, value in products.items() if size <= 3)
    assert before == sum(products.values())
    survivors = [record for record in records if not record["excluded_by_transversal"]]
    benchmark = [record for record in survivors if F(record["spectrum"]["objective"]) > 3]
    return {
        "scope": source["scope"], "objective_strict_ceiling": "10/3", "girth_minimum": 4,
        "target_solver_calls": 0, "target_graph_enumerations": 0,
        "target_row_subsets_enumerated": False,
        "input_spectrum_count": len(records), "transversal_histogram": dict(sorted(hist.items())),
        "transversal_histogram_by_order": {str(n): dict(sorted(counts.items())) for n, counts in sorted(by_order.items())},
        "labeled_row_domain_product_by_transversal": dict(sorted(products.items())),
        "excluded_spectrum_count": len(records) - len(survivors),
        "remaining_spectrum_count": len(survivors), "critical_four_cycle_spectrum_count": hist[4],
        "labeled_row_domain_reduction": {"before": before, "excluded": rejected, "remaining": before - rejected,
                                         "excluded_fraction": str(F(rejected, before))},
        "remaining_spectra_at_most_triangle_threshold": len(survivors) - len(benchmark),
        "remaining_benchmark_only_spectrum_count": len(benchmark),
        "remaining_benchmark_only_row_domain_product": sum(record["spectrum"]["labeled_row_choice_product"] for record in benchmark),
        "records": records, "controls": controls(), "elapsed_seconds": time.monotonic() - started,
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in
                          ("direction_spectrum_gate.py", "direction_spectrum_gate.md", "direction_core_search.py",
                           "direction_core_search.md", "direction_core_search.json")},
    }


if __name__ == "__main__":
    result = run()
    (HERE / "direction_spectrum_gate.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("records", "controls")}, indent=2))
