"""Exact finite Gram relaxation of the 144-state port moment gate.

This constructs no routing or transition matrix and invokes no solver.
Run from the research unit with ``uv run python work/port_moment.py``.
"""

from __future__ import annotations

from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import time


HERE = Path(__file__).resolve().parent


def zeros(n: int) -> list[list[F]]:
    return [[F(0) for _ in range(n)] for _ in range(n)]


def ldlt(matrix: list[list[F]]) -> tuple[list[list[F]], list[F]]:
    """Positive rational LDL^T, with exact reconstruction as a separate check."""
    n = len(matrix)
    assert all(len(row) == n for row in matrix)
    assert all(matrix[i][j] == matrix[j][i] for i in range(n) for j in range(n))
    lower = zeros(n)
    diagonal: list[F] = []
    for i in range(n):
        pivot = matrix[i][i] - sum(lower[i][k] ** 2 * diagonal[k] for k in range(i))
        assert pivot > 0, (i, pivot)
        diagonal.append(pivot)
        lower[i][i] = F(1)
        for j in range(i + 1, n):
            lower[j][i] = (matrix[j][i] - sum(lower[j][k] * lower[i][k] * diagonal[k] for k in range(i))) / pivot
    assert all(
        matrix[i][j] == sum(lower[i][k] * diagonal[k] * lower[j][k] for k in range(n))
        for i in range(n) for j in range(n)
    )
    return lower, diagonal


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, list):
        return [encode(item) for item in value]
    if isinstance(value, dict):
        return {key: encode(item) for key, item in value.items()}
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def diagnostic() -> dict:
    start = time.monotonic()
    data = json.loads((HERE / "direction_alternative.json").read_text())
    family = data["proposed_family"]
    gate = family["normalized_moment_gate"]
    assert sum(family["block_sizes"]) == 144
    assert gate["doubly_stochastic_for_every_wiring"]
    assert gate["required_zero_trace_powers"] == list(range(1, 12))
    assert gate["singular_values"] == [
        {"value": "1", "multiplicity": 8},
        {"value": "sqrt(3)/9", "multiplicity": 36},
        {"value": "1/8", "multiplicity": 100},
    ]
    singular_squares = [F(1)] * 8 + [F(1, 27)] * 36 + [F(1, 64)] * 100
    norm_squared = sum(singular_squares)
    assert norm_squared == F(gate["frobenius_norm_squared"]) == F(523, 48)

    # Labels are I-U, F_1-U,...,F_11-U, B_1-U,...,B_11-U.
    d = [F(475, 48)] + [F(7) - F(i - 2, 10) for i in range(2, 12)]
    residual = zeros(23)
    residual[0][0] = F(143)
    for a in range(1, 23):
        residual[0][a] = residual[a][0] = F(-1)
    for i in range(1, 12):
        residual[i][i] = residual[11 + i][11 + i] = d[i - 1]
        for j in range(1, 12):
            value = F(-1 if i + j <= 11 else 0)
            residual[i][11 + j] = residual[11 + j][i] = value
    _, residual_pivots = ldlt(residual)

    # Restore the common unit U, orthogonal to all residual vectors.
    # Gram labels: U,I,F_1,...,F_11,B_1,...,B_11.
    gram = [[F(1) for _ in range(24)] for _ in range(24)]
    for i in range(23):
        for j in range(23):
            gram[i + 1][j + 1] = 1 + residual[i][j]
    assert all(entry >= 0 for row in gram for entry in row)
    assert gram[1][1] == 144
    assert all(gram[1][i] == 0 for i in range(2, 24))
    traces = {k: F(0 if k <= 11 else 1) for k in range(1, 23)}
    for i in range(1, 12):
        for j in range(1, 12):
            assert gram[1 + i][12 + j] == traces[i + j]
            assert gram[1 + i][1 + j] == gram[12 + i][12 + j]
    # The adjoint identity on the known chains depends only on i+j.
    assert all(traces[i + 1 + j] == traces[i + j + 1] for i in range(1, 11) for j in range(1, 11))

    forward = [[gram[i + 1][j + 1] for j in range(12)] for i in range(12)]
    contraction = [[forward[i][j] - forward[i + 1][j + 1] for j in range(11)] for i in range(11)]
    _, contraction_pivots = ldlt(contraction)
    # The backward power chain has exactly the same Gram matrix.
    assert all(forward[i][j] == gram[(1 if i == 0 else 12 + i)][(1 if j == 0 else 12 + j)] for i in range(12) for j in range(12))

    power_norms = [1 + value for value in d]
    power_caps = [sum(value ** k for value in singular_squares) for k in range(1, 12)]
    assert power_norms[0] == power_caps[0] == norm_squared
    assert all(1 <= actual <= cap for actual, cap in zip(power_norms, power_caps))
    assert all(power_norms[i] >= power_norms[i + 1] for i in range(10))
    assert contraction[0][0] == F(6389, 48)
    schur = F(6389, 48) - F(48, 139) - 90
    assert schur > 0

    return encode({
        "verified_finite_relaxation": True,
        "actual_matrix_constructed": False,
        "exact_singular_spectrum_realization_verified": False,
        "port_routing_constructed": False,
        "excludes_port_family": False,
        "solver_calls": 0,
        "numerical_optimization_calls": 0,
        "source_sha256": {
            name: sha256(HERE / name)
            for name in ("port_moment.py", "direction_alternative.md", "direction_alternative.json", "direction_alternative.py")
        },
        "dimension": 144,
        "frobenius_squared": norm_squared,
        "traces_through_22": {str(k): value for k, value in traces.items()},
        "residual_power_norms_squared": d,
        "power_norms_squared": power_norms,
        "power_norm_upper_bounds_from_singular_values": power_caps,
        "residual_gram": residual,
        "residual_gram_ldlt_positive_pivots": residual_pivots,
        "full_gram_labels": ["U", "I"] + [f"F_{i}" for i in range(1, 12)] + [f"B_{i}" for i in range(1, 12)],
        "full_gram": gram,
        "forward_and_backward_contraction_difference": contraction,
        "contraction_ldlt_positive_pivots": contraction_pivots,
        "contraction_schur_complement": schur,
        "scope": "Exact feasible rational finite Gram relaxation only. It does not enforce finite-matrix product consistency, entrywise nonnegativity, or exact singular-spectrum realization.",
        "diagnostic_seconds": round(time.monotonic() - start, 6),
    })


if __name__ == "__main__":
    result = diagnostic()
    output = HERE / "port_moment.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("verified_finite_relaxation", "actual_matrix_constructed", "excludes_port_family", "diagnostic_seconds")}))
