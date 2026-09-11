"""Write exact, deterministic comparison graphs; none is a CH counterexample."""

import argparse
import json
from pathlib import Path


def circulant(n: int, r: int) -> list[list[int]]:
    if not 1 <= r < n:
        raise ValueError("expected 1 <= r < n")
    return [[(u + step) % n for step in range(1, r + 1)] for u in range(n)]


def baseline_graphs() -> dict[str, dict]:
    c78 = circulant(78, 7)
    deletion = [[v - 1 for v in c78[u] if v != 0] for u in range(1, 78)]
    return {
        "circulant77": {
            "n": 77,
            "r": 7,
            "adjacency": circulant(77, 7),
            "description": "All positive steps 1 through 7 modulo 77; girth 11.",
        },
        "circulant78": {
            "n": 78,
            "r": 7,
            "adjacency": c78,
            "description": "All positive steps 1 through 7 modulo 78; girth 12.",
        },
        "deleted78": {
            "n": 77,
            "r": 6,
            "adjacency": deletion,
            "target_r": 7,
            "description": "Delete vertex 0 from circulant78 and relabel old u as u-1; seven rows have degree 6, so this is only an incomplete seed for CH77.",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, graph in baseline_graphs().items():
        path = args.output_dir / f"{name}.json"
        path.write_text(json.dumps(graph, indent=2) + "\n")
        print(path)


if __name__ == "__main__":
    main()
