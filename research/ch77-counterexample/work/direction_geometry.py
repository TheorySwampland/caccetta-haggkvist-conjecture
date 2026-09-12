#!/usr/bin/env python3
"""Fixed W(3,4) incidence-order diagnostic; standard-library Python only.

Commands (run later with ``uv run work/direction_geometry.py``):
  prepare --output MODEL.json
  control --model MODEL.json --output PREFIX
  search --model MODEL.json --output PREFIX
  check --model MODEL.json --candidate PREFIX.candidate.json --output CHECK.json

``check`` optionally accepts --trace PREFIX.trace.json for deterministic replay.
The search uses one fixed trajectory. Its two-color gate is necessary, not
sufficient, for the required full directed girth. Budget exhaustion is never an
UNSAT result. Geometry preparation and final graph analysis are outside the
30-second search budget. No graph is constructed during the search trajectory.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import random
import sys
import time
from typing import Any


Q = 4
N = 85
R = 10
COLOR_COUNT = 5
SEED = 20260912
MAX_ITERATIONS = 200000
MAX_SECONDS = 30.0
GATE = 10
PAIRS = list(combinations(range(COLOR_COUNT), 2))
PROTOCOL = {
    "q": Q,
    "n": N,
    "r": R,
    "field": "F2[a]/(a^2+a+1); 0,1,a,a+1 encoded as 0,1,2,3",
    "symplectic_form": "x0*y1+x1*y0+x2*y3+x3*y2",
    "point_order": "first nonzero coordinate normalized to 1; tuple lexicographic",
    "line_order": "sorted point-id tuples, tuple lexicographic",
    "control_coloring": "successive DFS augmenting perfect matchings; points and remaining lines ascending",
    "pair_permutation": "f_j^{-1} composed with f_i, for i<j",
    "cycle_order": "smallest unvisited point first, follow permutation forward",
    "seed": SEED,
    "maximum_iterations": MAX_ITERATIONS,
    "maximum_search_seconds": MAX_SECONDS,
    "trajectory_count": 1,
    "gate": GATE,
    "score": "(min(shortest_halfcycle,10), -sum(max(0,10-length)^2), -count(length<10))",
    "proposal": "uniform color pair, then uniform cycle of that pair",
    "acceptance": "nonworse always; otherwise rng.randrange(20)==0",
    "retention": "first coloring with each strictly improved score; first tie retained",
    "stopping": "initial or retained minimum halfcycle >=10, or first budget reached",
    "clock_boundary": "starts before initial pair-cycle evaluation; checked before every proposal; final analysis excluded",
}


class ValidationError(ValueError):
    """An input or reconstructed mathematical invariant is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def raw_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def gf_mul(left: int, right: int) -> int:
    result = 0
    while right:
        if right & 1:
            result ^= left
        right >>= 1
        left <<= 1
        if left & 4:
            left ^= 7
    return result


def normalize(vector: tuple[int, ...]) -> tuple[int, ...]:
    pivot = next((value for value in vector if value), None)
    require(pivot is not None, "The zero vector has no projective normalization.")
    inverse = next(value for value in range(1, Q) if gf_mul(pivot, value) == 1)
    return tuple(gf_mul(inverse, value) for value in vector)


def symplectic(left: tuple[int, ...], right: tuple[int, ...]) -> int:
    return (
        gf_mul(left[0], right[1])
        ^ gf_mul(left[1], right[0])
        ^ gf_mul(left[2], right[3])
        ^ gf_mul(left[3], right[2])
    )


def generate_geometry() -> tuple[list[tuple[int, ...]], list[tuple[int, ...]]]:
    points = sorted({normalize(vector) for vector in product(range(Q), repeat=4) if any(vector)})
    point_id = {point: index for index, point in enumerate(points)}
    line_set: set[tuple[int, ...]] = set()
    for left_id, right_id in combinations(range(len(points)), 2):
        left, right = points[left_id], points[right_id]
        if symplectic(left, right):
            continue
        span = {
            point_id[normalize(tuple(gf_mul(a, x) ^ gf_mul(b, y) for x, y in zip(left, right)))]
            for a, b in product(range(Q), repeat=2)
            if a or b
        }
        line_set.add(tuple(sorted(span)))
    return points, sorted(line_set)


def geometry_validation(points: list[tuple[int, ...]], lines: list[tuple[int, ...]]) -> dict[str, Any]:
    require(len(points) == N and len(set(points)) == N, "Expected 85 distinct projective points.")
    require(points == sorted(points), "Point identifiers must follow tuple lexicographic order.")
    require(all(len(point) == 4 and all(type(x) is int and 0 <= x < Q for x in point) for point in points), "Invalid field vector.")
    require(all(any(point) and next(x for x in point if x) == 1 for point in points), "Points must be normalized.")
    require(len(lines) == N and len(set(lines)) == N and lines == sorted(lines), "Expected 85 distinct lexicographically ordered lines.")
    incidence = [[] for _ in points]
    pair_line: dict[tuple[int, int], int] = {}
    for line_id, line in enumerate(lines):
        require(len(line) == COLOR_COUNT and len(set(line)) == COLOR_COUNT, "Every line must have five distinct points.")
        require(tuple(sorted(line)) == line and all(type(point) is int and 0 <= point < N for point in line), "Invalid line point identifiers.")
        for point in line:
            incidence[point].append(line_id)
        for left, right in combinations(line, 2):
            require(symplectic(points[left], points[right]) == 0, "A line contains a nonorthogonal pair.")
            require((left, right) not in pair_line, "Two distinct lines share two points.")
            pair_line[left, right] = line_id
    require(all(len(row) == COLOR_COUNT for row in incidence), "Every point must lie on five lines.")
    for left, right in combinations(range(N), 2):
        require(((left, right) in pair_line) == (symplectic(points[left], points[right]) == 0), "Incidence and orthogonality disagree.")
    triangle_count = 0
    for left, middle, right in combinations(range(N), 3):
        first = pair_line.get((left, middle))
        second = pair_line.get((middle, right))
        third = pair_line.get((left, right))
        if first is not None and second is not None and third is not None:
            require(first == second == third, "A geometric triangle uses distinct lines.")
            triangle_count += 1
    neighbors = [set() for _ in points]
    for left, right in pair_line:
        neighbors[left].add(right)
        neighbors[right].add(left)
    require(all(len(row) == 20 for row in neighbors), "Collinearity valency is not 20.")
    for left, right in combinations(range(N), 2):
        expected = 3 if right in neighbors[left] else 5
        require(len(neighbors[left] & neighbors[right]) == expected, "Generalized-quadrangle common-neighbor count failed.")
    return {
        "valid": True,
        "point_count": N,
        "line_count": N,
        "point_per_line": COLOR_COUNT,
        "line_per_point": COLOR_COUNT,
        "flag_count": N * COLOR_COUNT,
        "collinear_pair_count": len(pair_line),
        "geometric_triangle_count": triangle_count,
        "all_geometric_triangles_on_one_line": True,
        "unique_line_for_every_collinear_pair": True,
        "collinearity_valency": 20,
        "noncollinear_point_count_per_point": 64,
    }


def initial_matchings(lines: list[tuple[int, ...]]) -> list[list[int]]:
    remaining = [set() for _ in range(N)]
    for line_id, line in enumerate(lines):
        for point in line:
            remaining[point].add(line_id)
    matchings = []
    for _color in range(COLOR_COUNT):
        line_owner = [-1] * N
        point_line = [-1] * N

        def augment(point: int, visited: set[int]) -> bool:
            for line in sorted(remaining[point]):
                if line in visited:
                    continue
                visited.add(line)
                owner = line_owner[line]
                if owner == -1 or augment(owner, visited):
                    line_owner[line] = point
                    point_line[point] = line
                    return True
            return False

        for point in range(N):
            require(augment(point, set()), "The regular incidence graph unexpectedly has no perfect matching.")
        matchings.append(point_line)
        for point, line in enumerate(point_line):
            remaining[point].remove(line)
    validate_matchings(lines, matchings)
    return matchings


def validate_matchings(lines: list[tuple[int, ...]], matchings: Any) -> None:
    require(type(matchings) is list and len(matchings) == COLOR_COUNT, "Expected five color matchings.")
    for row in matchings:
        require(type(row) is list and len(row) == N, "Each matching must specify 85 points.")
        require(all(type(line) is int and 0 <= line < N for line in row), "Invalid matching line identifier.")
        require(len(set(row)) == N, "Each color must be a bijection between points and lines.")
        require(all(point in lines[line] for point, line in enumerate(row)), "A matching edge is not incident.")
    for point in range(N):
        require(len({matchings[color][point] for color in range(COLOR_COUNT)}) == COLOR_COUNT, "A flag receives multiple colors.")


def load_model(path: Path) -> tuple[dict[str, Any], list[tuple[int, ...]], list[tuple[int, ...]]]:
    model = read_json(path)
    require(type(model) is dict and model.get("schema") == "direction_geometry.model.v1", "Unrecognized model schema.")
    require(model.get("protocol") == PROTOCOL, "The model does not use the frozen protocol.")
    points = [tuple(point) for point in model["points"]]
    lines = [tuple(line) for line in model["lines"]]
    geometry_validation(points, lines)
    validate_matchings(lines, model["control_matchings"])
    require(model["control_matchings"] == initial_matchings(lines), "The control coloring is not the prescribed deterministic coloring.")
    return model, points, lines


def pair_cycles(matchings: list[list[int]]) -> list[dict[str, Any]]:
    inverse = [[-1] * N for _ in range(COLOR_COUNT)]
    for color, matching in enumerate(matchings):
        for point, line in enumerate(matching):
            inverse[color][line] = point
    result = []
    for lower, upper in PAIRS:
        permutation = [inverse[upper][matchings[lower][point]] for point in range(N)]
        visited = [False] * N
        cycles = []
        for start in range(N):
            if visited[start]:
                continue
            cycle = []
            point = start
            while not visited[point]:
                visited[point] = True
                cycle.append(point)
                point = permutation[point]
            require(point == start, "Color composition is not a permutation cycle.")
            cycles.append(cycle)
        result.append({"pair": [lower, upper], "cycles": cycles, "lengths": [len(cycle) for cycle in cycles]})
    return result


def cycle_score(cycles: list[dict[str, Any]]) -> tuple[int, int, int]:
    lengths = [length for item in cycles for length in item["lengths"]]
    return min(min(lengths), GATE), -sum((GATE - length) ** 2 for length in lengths if length < GATE), -sum(length < GATE for length in lengths)


def kempe_swap(matchings: list[list[int]], pair: list[int], cycle: list[int]) -> None:
    lower, upper = pair
    for point in cycle:
        matchings[lower][point], matchings[upper][point] = matchings[upper][point], matchings[lower][point]


def flag_colors(matchings: list[list[int]]) -> list[dict[int, int]]:
    result: list[dict[int, int]] = [{} for _ in range(N)]
    for color, matching in enumerate(matchings):
        for point, line in enumerate(matching):
            result[point][line] = color
    return result


def construct_adjacency(lines: list[tuple[int, ...]], matchings: list[list[int]]) -> list[list[int]]:
    colors = flag_colors(matchings)
    adjacency = [set() for _ in range(N)]
    for line_id, line in enumerate(lines):
        ordered = sorted(line, key=lambda point: colors[point][line_id])
        for earlier in range(COLOR_COUNT):
            adjacency[ordered[earlier]].update(ordered[earlier + 1 :])
    return [sorted(row) for row in adjacency]


def shortest_cycle(adjacency: list[list[int]]) -> list[int] | None:
    best = None
    for root in range(N):
        distance = [-1] * N
        parent = [-1] * N
        distance[root] = 0
        queue = deque([root])
        while queue:
            source = queue.popleft()
            for target in adjacency[source]:
                if target == root:
                    if best is None or distance[source] + 1 < len(best) - 1:
                        path = [source]
                        while path[-1] != root:
                            path.append(parent[path[-1]])
                        best = list(reversed(path)) + [root]
                elif distance[target] == -1:
                    distance[target] = distance[source] + 1
                    parent[target] = source
                    queue.append(target)
    return best


def classify_cycle(cycle: list[int], lines: list[tuple[int, ...]], matchings: list[list[int]]) -> dict[str, Any]:
    colors = flag_colors(matchings)
    lookup = {pair: line_id for line_id, line in enumerate(lines) for pair in combinations(line, 2)}
    arcs = []
    distinct = set()
    for source, target in zip(cycle, cycle[1:]):
        line = lookup[tuple(sorted((source, target)))]
        before, after = colors[source][line], colors[target][line]
        require(before < after, "Cycle witness contains an incorrectly directed arc.")
        distinct.update((before, after))
        arcs.append({"source": source, "target": target, "line": line, "source_incidence_color": before, "target_incidence_color": after})
    return {
        "arc": arcs,
        "distinct_incidence_colors": sorted(distinct),
        "distinct_incidence_color_count": len(distinct),
        "distinct_line_count": len({arc["line"] for arc in arcs}),
        "category": "two_incidence_colors" if len(distinct) == 2 else "three_or_more_incidence_colors",
    }


def analyze_graph(lines: list[tuple[int, ...]], matchings: list[list[int]], adjacency: list[list[int]]) -> dict[str, Any]:
    validate_matchings(lines, matchings)
    require(len(adjacency) == N, "Invalid adjacency row count.")
    require(all(type(row) is list and all(type(target) is int and 0 <= target < N for target in row) for row in adjacency), "Invalid adjacency target.")
    require(all(len(row) == len(set(row)) for row in adjacency), "Repeated outgoing target.")
    outdegree = [len(row) for row in adjacency]
    indegree = [0] * N
    sets = [set(row) for row in adjacency]
    for row in adjacency:
        for target in row:
            indegree[target] += 1
    loops = [point for point in range(N) if point in sets[point]]
    digons = [[left, right] for left in range(N) for right in adjacency[left] if left < right and left in sets[right]]
    triangles = []
    for left in range(N):
        for middle in adjacency[left]:
            for right in adjacency[middle]:
                if left < middle and left < right and left in sets[right]:
                    triangles.append([left, middle, right, left])
    require(outdegree == [R] * N and indegree == [R] * N, "The graph is not balanced 10-regular.")
    require(not loops and not digons and not triangles, "The geometric orientation contains a cycle shorter than four.")
    cycle = shortest_cycle(adjacency)
    require(cycle is not None, "A positive-outdegree finite graph unexpectedly has no directed cycle.")
    require(len(set(cycle[:-1])) == len(cycle) - 1 and cycle[0] == cycle[-1], "The shortest-cycle witness is not simple and closed.")
    girth = len(cycle) - 1
    pairs = pair_cycles(matchings)
    require(all(length >= 4 for item in pairs for length in item["lengths"]), "Incidence girth permits an impossible short two-color cycle.")
    for item in pairs:
        for pair_cycle in item["cycles"]:
            require(all(target in sets[source] for source, target in zip(pair_cycle, pair_cycle[1:] + pair_cycle[:1])), "A color-pair cycle is not directed in the full graph.")
    collinear = {pair for line in lines for pair in combinations(line, 2)}
    histogram: Counter[int] = Counter()
    collinear_histogram: Counter[int] = Counter()
    noncollinear_histogram: Counter[int] = Counter()
    sharing_total = 0
    collinear_total = 0
    for left, right in combinations(range(N), 2):
        count = len(sets[left] & sets[right])
        histogram[count] += 1
        sharing_total += count
        if (left, right) in collinear:
            collinear_histogram[count] += 1
            collinear_total += count
        else:
            noncollinear_histogram[count] += 1
    require(sharing_total == N * R * (R - 1) // 2, "Target-sharing double count failed.")
    require(collinear_total == N * 10, "Within-line sharing identity failed.")
    score = cycle_score(pairs)
    shortest_pair_length, shortest_pair_colors, shortest_pair_points = min(
        (len(pair_cycle), item["pair"], pair_cycle)
        for item in pairs
        for pair_cycle in item["cycles"]
    )
    return {
        "valid_graph": True,
        "n": N,
        "r": R,
        "arc_count": sum(outdegree),
        "outdegree": outdegree,
        "indegree": indegree,
        "loop_count": len(loops),
        "digon_count": len(digons),
        "directed_triangle_count": len(triangles),
        "weighted_tau": {"numerator": 17, "denominator": 2, "value": 8.5},
        "ceil_n_over_r": 9,
        "required_directed_girth": GATE,
        "directed_girth": girth,
        "required_girth_deficit": max(0, GATE - girth),
        "mass_gap_to_actual_girth": {"numerator": 19 - 2 * girth, "denominator": 2},
        "vertex_gap_to_actual_girth": 95 - 10 * girth,
        "shortest_directed_cycle": cycle,
        "shortest_cycle_classification": classify_cycle(cycle, lines, matchings),
        "pair_cycle": pairs,
        "pair_cycle_score": list(score),
        "minimum_pair_halfcycle_length": min(length for item in pairs for length in item["lengths"]),
        "shortest_two_color_return": {
            "pair": shortest_pair_colors,
            "length": shortest_pair_length,
            "closed_point_cycle": shortest_pair_points + shortest_pair_points[:1],
            "classification": classify_cycle(shortest_pair_points + shortest_pair_points[:1], lines, matchings),
        },
        "pair_cycle_gate_passed": score[0] == GATE,
        "candidate_meets_full_girth_requirement": girth >= GATE,
        "is_counterexample": girth >= GATE,
        "target_sharing": {
            "predecessor_count_per_target": R,
            "unordered_source_pair_histogram": dict(sorted(histogram.items())),
            "collinear_source_pair_histogram": dict(sorted(collinear_histogram.items())),
            "noncollinear_source_pair_histogram": dict(sorted(noncollinear_histogram.items())),
            "source_pair_common_target_incidence_count": sharing_total,
            "collinear_contribution": collinear_total,
            "noncollinear_contribution": sharing_total - collinear_total,
            "noncollinear_average": {"numerator": 35, "denominator": 32},
        },
        "adjacency_sha256": canonical_hash(adjacency),
        "scope": "One fixed W(3,4) diagnostic; a failed gate or failed candidate is not a family exclusion or an UNSAT claim. The full uniform cover value 17/2 does not exclude smaller induced supports; no support search is performed.",
    }


def provenance(model_path: Path) -> dict[str, str]:
    return {"model_sha256": raw_hash(model_path), "code_sha256": raw_hash(Path(__file__)), "python_version": sys.version.split()[0]}


def emit_candidate(prefix: Path, model_path: Path, lines: list[tuple[int, ...]], matchings: list[list[int]], mode: str, search: dict[str, Any] | None = None) -> dict[str, Any]:
    adjacency = construct_adjacency(lines, matchings)
    analysis = analyze_graph(lines, matchings, adjacency)
    origin = provenance(model_path)
    candidate = {
        "schema": "direction_geometry.candidate.v1",
        "mode": mode,
        "n": N,
        "r": R,
        "matchings": matchings,
        "matchings_sha256": canonical_hash(matchings),
        "adjacency": adjacency,
        "analysis": analysis,
        "provenance": origin,
    }
    if search is not None:
        candidate["search"] = search
    candidate_path = Path(str(prefix) + ".candidate.json")
    graph_path = Path(str(prefix) + ".graph.json")
    analysis_path = Path(str(prefix) + ".analysis.json")
    write_json(candidate_path, candidate)
    write_json(graph_path, {"n": N, "r": R, "adjacency": adjacency})
    write_json(analysis_path, {**analysis, "provenance": origin, "mode": mode})
    return {
        "candidate": str(candidate_path),
        "graph": str(graph_path),
        "analysis": str(analysis_path),
        "directed_girth": analysis["directed_girth"],
        "pair_cycle_score": analysis["pair_cycle_score"],
        "pair_cycle_gate_passed": analysis["pair_cycle_gate_passed"],
        "is_counterexample": analysis["is_counterexample"],
    }


def command_prepare(args: argparse.Namespace) -> dict[str, Any]:
    points, lines = generate_geometry()
    validation = geometry_validation(points, lines)
    model = {
        "schema": "direction_geometry.model.v1",
        "protocol": PROTOCOL,
        "points": points,
        "lines": lines,
        "control_matchings": initial_matchings(lines),
        "geometry_validation": validation,
    }
    write_json(args.output, model)
    return {"model": str(args.output), "model_sha256": raw_hash(args.output), "geometry_validation": validation}


def command_control(args: argparse.Namespace) -> dict[str, Any]:
    model, _points, lines = load_model(args.model)
    return emit_candidate(args.output, args.model, lines, model["control_matchings"], "control")


def command_search(args: argparse.Namespace) -> dict[str, Any]:
    model, _points, lines = load_model(args.model)
    current = [row[:] for row in model["control_matchings"]]
    rng = random.Random(SEED)
    accepted = []
    started = time.monotonic()
    current_cycles = pair_cycles(current)
    current_score = cycle_score(current_cycles)
    initial_score = current_score
    best = [row[:] for row in current]
    best_score = current_score
    best_iteration = 0
    improvement = [{"iteration": 0, "score": list(best_score), "matchings_sha256": canonical_hash(best)}]
    iterations = 0
    stop_reason = "pair_cycle_gate_reached" if best_score[0] == GATE else None
    while stop_reason is None:
        if iterations >= MAX_ITERATIONS:
            stop_reason = "iteration_budget_exhausted"
            break
        if time.monotonic() - started >= MAX_SECONDS:
            stop_reason = "wall_clock_budget_exhausted"
            break
        iterations += 1
        pair_index = rng.randrange(len(PAIRS))
        item = current_cycles[pair_index]
        cycle = item["cycles"][rng.randrange(len(item["cycles"]))]
        kempe_swap(current, item["pair"], cycle)
        proposed_cycles = pair_cycles(current)
        proposed_score = cycle_score(proposed_cycles)
        keep = proposed_score >= current_score or rng.randrange(20) == 0
        if keep:
            current_cycles, current_score = proposed_cycles, proposed_score
            improved = current_score > best_score
            if improved:
                best = [row[:] for row in current]
                best_score = current_score
                best_iteration = iterations
                improvement.append({"iteration": iterations, "score": list(best_score), "matchings_sha256": canonical_hash(best)})
            accepted.append([iterations, item["pair"][0], item["pair"][1], cycle[0]])
            if best_score[0] == GATE:
                stop_reason = "pair_cycle_gate_reached"
        else:
            kempe_swap(current, item["pair"], cycle)
    elapsed = time.monotonic() - started
    trace = {
        "schema": "direction_geometry.trace.v1",
        "provenance": provenance(args.model),
        "protocol": PROTOCOL,
        "initial_score": list(initial_score),
        "accepted_move": accepted,
        "accepted_move_format": "[proposal_iteration, lower_color, upper_color, smallest_point_of_selected_current_cycle]",
        "strict_best_improvement": improvement,
        "proposed_move_count": iterations,
        "accepted_move_count": len(accepted),
        "strict_best_iteration": best_iteration,
        "strict_best_score": list(best_score),
        "strict_best_matchings_sha256": canonical_hash(best),
        "final_walk_score": list(current_score),
        "stop_reason": stop_reason,
        "search_elapsed_seconds": elapsed,
        "search_overrun_seconds": max(0.0, elapsed - MAX_SECONDS),
        "pair_cycle_gate_passed": best_score[0] == GATE,
        "is_unsat_result": False,
    }
    trace_path = Path(str(args.output) + ".trace.json")
    write_json(trace_path, trace)
    search = {key: value for key, value in trace.items() if key not in ("accepted_move", "strict_best_improvement", "protocol", "provenance", "schema")}
    search.update({"trace_file": str(trace_path), "trace_sha256": raw_hash(trace_path)})
    result = emit_candidate(args.output, args.model, lines, best, "search", search)
    result.update({"trace": str(trace_path), "search": search})
    return result


def independently_reconstruct_model(model: dict[str, Any]) -> tuple[list[tuple[int, ...]], list[tuple[int, ...]]]:
    """Use common perpendiculars and a multiplication table, not span generation."""
    require(model.get("schema") == "direction_geometry.model.v1" and model.get("protocol") == PROTOCOL, "Unrecognized model or protocol.")
    table = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
    points = [vector for vector in product(range(4), repeat=4) if any(vector) and next(x for x in vector if x) == 1]
    require(model.get("points") == [list(point) for point in points], "Recorded points differ from the independent projective enumeration.")

    def perpendicular(left: tuple[int, ...], right: tuple[int, ...]) -> bool:
        value = table[left[0]][right[1]] ^ table[left[1]][right[0]] ^ table[left[2]][right[3]] ^ table[left[3]][right[2]]
        return value == 0

    orthogonal = [{other for other in range(N) if perpendicular(point, points[other])} for point in points]
    line_set = set()
    for left, right in combinations(range(N), 2):
        if right in orthogonal[left]:
            line = tuple(sorted(orthogonal[left] & orthogonal[right]))
            require(len(line) == COLOR_COUNT, "An independent common perpendicular is not a projective line.")
            line_set.add(line)
    lines = sorted(line_set)
    require(model.get("lines") == [list(line) for line in lines], "Recorded lines differ from independent common-perpendicular reconstruction.")
    geometry_validation(points, lines)
    validate_matchings(lines, model["control_matchings"])
    require(model["control_matchings"] == initial_matchings(lines), "Control coloring differs from the prescribed deterministic matching algorithm.")
    return points, lines


def independently_reconstruct_adjacency(lines: list[tuple[int, ...]], matchings: list[list[int]]) -> list[list[int]]:
    """Inspect each ordered point pair rather than emitting a tournament per line."""
    ranks = [[-1] * N for _ in range(N)]
    for color in range(COLOR_COUNT):
        for point in range(N):
            ranks[point][matchings[color][point]] = color
    incident = [set() for _ in range(N)]
    for line_id, line in enumerate(lines):
        for point in line:
            incident[point].add(line_id)
    adjacency = [[] for _ in range(N)]
    for source in range(N):
        for target in range(N):
            if source == target:
                continue
            common = incident[source] & incident[target]
            require(len(common) <= 1, "Independent arc reconstruction found two common lines.")
            if common:
                line = next(iter(common))
                if ranks[source][line] < ranks[target][line]:
                    adjacency[source].append(target)
    return adjacency


def boolean_girth(adjacency: list[list[int]]) -> int | None:
    """Independent reachability powers, without BFS or witness reconstruction."""
    arc_masks = [sum(1 << target for target in row) for row in adjacency]
    power = [1 << point for point in range(N)]
    for length in range(1, N + 1):
        following = []
        for mask in power:
            reachable = 0
            while mask:
                bit = mask & -mask
                reachable |= arc_masks[bit.bit_length() - 1]
                mask ^= bit
            following.append(reachable)
        power = following
        if any(mask & (1 << point) for point, mask in enumerate(power)):
            return length
    return None


def replay_trace(model: dict[str, Any], trace: dict[str, Any], expected: list[list[int]]) -> dict[str, Any]:
    """Replay the exact proposal count with the clock disabled; verify all moves."""
    require(trace.get("schema") == "direction_geometry.trace.v1" and trace.get("protocol") == PROTOCOL, "Unrecognized trace or protocol.")
    count = trace.get("proposed_move_count")
    require(type(count) is int and 0 <= count <= MAX_ITERATIONS, "Invalid replay proposal count.")
    current = [row[:] for row in model["control_matchings"]]
    current_cycles = pair_cycles(current)
    current_score = cycle_score(current_cycles)
    require(trace.get("initial_score") == list(current_score), "Initial trace score mismatch.")
    best = [row[:] for row in current]
    best_score, best_iteration = current_score, 0
    improvement = [{"iteration": 0, "score": list(best_score), "matchings_sha256": canonical_hash(best)}]
    rng = random.Random(SEED)
    observed = []
    for iteration in range(1, count + 1):
        require(best_score[0] < GATE, "The trace continued after reaching its gate.")
        item = current_cycles[rng.randrange(len(PAIRS))]
        cycle = item["cycles"][rng.randrange(len(item["cycles"]))]
        kempe_swap(current, item["pair"], cycle)
        proposed_cycles = pair_cycles(current)
        proposed_score = cycle_score(proposed_cycles)
        keep = proposed_score >= current_score or rng.randrange(20) == 0
        if keep:
            current_cycles, current_score = proposed_cycles, proposed_score
            improved = current_score > best_score
            if improved:
                best = [row[:] for row in current]
                best_score, best_iteration = current_score, iteration
                improvement.append({"iteration": iteration, "score": list(best_score), "matchings_sha256": canonical_hash(best)})
            observed.append([iteration, item["pair"][0], item["pair"][1], cycle[0]])
        else:
            kempe_swap(current, item["pair"], cycle)
    require(trace.get("accepted_move") == observed, "Accepted-move trace differs from deterministic replay.")
    require(trace.get("strict_best_improvement") == improvement, "Strict-best improvement trace differs from deterministic replay.")
    require(trace.get("accepted_move_count") == len(observed), "Accepted-move count mismatch.")
    require(trace.get("strict_best_iteration") == best_iteration and trace.get("strict_best_score") == list(best_score), "Strict-best retention mismatch.")
    require(trace.get("final_walk_score") == list(current_score), "Final walk score mismatch.")
    require(trace.get("strict_best_matchings_sha256") == canonical_hash(best), "Retained matching hash mismatch.")
    require(best == expected, "Candidate is not the first strict-best retained coloring.")
    require(trace.get("is_unsat_result") is False, "Trace incorrectly claims an UNSAT result.")
    require(trace.get("search_overrun_seconds") == max(0.0, trace.get("search_elapsed_seconds", -1) - MAX_SECONDS), "Reported deadline overrun is inconsistent.")
    reason = trace.get("stop_reason")
    require(reason in {"pair_cycle_gate_reached", "iteration_budget_exhausted", "wall_clock_budget_exhausted"}, "Unknown stop reason.")
    require((reason == "pair_cycle_gate_reached") == (best_score[0] == GATE), "Gate and stopping reason disagree.")
    if reason == "iteration_budget_exhausted":
        require(count == MAX_ITERATIONS, "Iteration-budget stop has the wrong proposal count.")
    if reason == "wall_clock_budget_exhausted":
        require(count < MAX_ITERATIONS and trace.get("search_elapsed_seconds", -1) >= MAX_SECONDS, "Wall-clock stop has inconsistent metadata.")
    return {"valid": True, "proposal_count": count, "accepted_move_count": len(observed), "strict_best_iteration": best_iteration, "clock_replayed": False}


def command_check(args: argparse.Namespace) -> dict[str, Any]:
    model = read_json(args.model)
    points, lines = independently_reconstruct_model(model)
    candidate = read_json(args.candidate)
    require(candidate.get("schema") == "direction_geometry.candidate.v1", "Unrecognized candidate schema.")
    require(type(candidate.get("n")) is int and candidate["n"] == N and type(candidate.get("r")) is int and candidate["r"] == R, "Incorrect candidate parameters.")
    require(candidate.get("provenance", {}).get("model_sha256") == raw_hash(args.model), "Candidate is bound to a different model file.")
    matchings = candidate["matchings"]
    validate_matchings(lines, matchings)
    require(candidate.get("matchings_sha256") == canonical_hash(matchings), "Candidate matching hash mismatch.")
    adjacency = independently_reconstruct_adjacency(lines, matchings)
    recorded = candidate.get("adjacency")
    require(type(recorded) is list and len(recorded) == N, "Invalid candidate adjacency shape.")
    require(all(type(row) is list and all(type(target) is int for target in row) for row in recorded), "Candidate adjacency contains a noninteger target.")
    require(recorded == adjacency, "Candidate adjacency differs from independent reconstruction.")
    analysis = analyze_graph(lines, matchings, adjacency)
    matrix_girth = boolean_girth(adjacency)
    require(matrix_girth == analysis["directed_girth"], "BFS and Boolean-power girths disagree.")
    require(candidate.get("analysis") == json.loads(json.dumps(analysis)), "Recorded analysis differs from recomputation.")
    replay = None
    if args.trace is not None:
        trace = read_json(args.trace)
        require(candidate.get("search", {}).get("trace_sha256") == raw_hash(args.trace), "Candidate is bound to a different trace file.")
        require(trace.get("provenance", {}).get("model_sha256") == raw_hash(args.model), "Trace is bound to a different model file.")
        replay = replay_trace(model, trace, matchings)
    report = {
        "schema": "direction_geometry.check.v1",
        "valid": True,
        "independent_geometry_reconstruction": "common perpendiculars using a fixed field multiplication table",
        "independent_arc_reconstruction": "ordered point pairs and incidence rank comparison",
        "geometry_validation": geometry_validation(points, lines),
        "perfect_incidence_coloring": True,
        "analysis_matches": True,
        "bfs_directed_girth": analysis["directed_girth"],
        "boolean_power_directed_girth": matrix_girth,
        "shortest_directed_cycle": analysis["shortest_directed_cycle"],
        "shortest_cycle_classification": analysis["shortest_cycle_classification"],
        "pair_cycle_score": analysis["pair_cycle_score"],
        "is_counterexample": analysis["is_counterexample"],
        "candidate_sha256": raw_hash(args.candidate),
        "provenance": provenance(args.model),
        "candidate_code_sha256": candidate["provenance"].get("code_sha256"),
        "candidate_code_matches_checker": candidate["provenance"].get("code_sha256") == raw_hash(Path(__file__)),
        "trace_replay": replay,
    }
    write_json(args.output, report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="Construct the one fixed geometry and deterministic control coloring.")
    prepare.add_argument("--output", type=Path, required=True)
    prepare.set_defaults(handler=command_prepare)
    for name, handler in (("control", command_control), ("search", command_search)):
        command = commands.add_parser(name)
        command.add_argument("--model", type=Path, required=True)
        command.add_argument("--output", type=Path, required=True, help="Output prefix, without .candidate.json or .graph.json.")
        command.set_defaults(handler=handler)
    check = commands.add_parser("check", help="Independently reconstruct and verify a recorded model and candidate.")
    check.add_argument("--model", type=Path, required=True)
    check.add_argument("--candidate", type=Path, required=True)
    check.add_argument("--output", type=Path, required=True)
    check.add_argument("--trace", type=Path, help="Also replay the recorded number of proposals with the clock disabled.")
    check.set_defaults(handler=command_check)
    args = parser.parse_args()
    try:
        result = args.handler(args)
    except (ValidationError, KeyError, TypeError, IndexError, OSError, json.JSONDecodeError) as error:
        print(json.dumps({"valid": False, "error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
