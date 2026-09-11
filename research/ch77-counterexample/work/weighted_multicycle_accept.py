"""Fail-closed acceptance for decoded weighted multicycle models."""

from verify_weighted import verify_weighted_data


def accept_model(encoding, output, *, require_counterexample):
    adjacency, weights = encoding.decode(output)
    cycles = encoding.forced_cycles
    if not cycles or sorted(v for cycle in cycles for v in cycle) != list(range(encoding.n)):
        raise ValueError("forced cycles must partition the base vertices")
    for cycle in cycles:
        if len(cycle) != 12 or any(cycle[(i + 1) % 12] not in adjacency[u]
                                  for i, u in enumerate(cycle)):
            raise ValueError("decoded model violates a prescribed directed 12-cycle")
    weighted = {"n": encoding.n, "adjacency": adjacency, "weights": weights,
                "r": encoding.demand, "target_n": encoding.budget, "girth": 12}
    verified = verify_weighted_data(weighted, pad=True)
    if (verified.get("valid_construction") is not True
            or verified.get("meets_required_girth") is not True
            or verified.get("satisfies_declared_model") is not True
            or (require_counterexample and verified.get("is_target_counterexample") is not True)):
        raise ValueError("independent weighted verifier did not confirm the required construction")
    return weighted, verified
