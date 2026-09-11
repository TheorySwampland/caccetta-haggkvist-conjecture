"""Independent, no-solver audit of the one-run target formula and record."""

import gzip
import hashlib
import json
from pathlib import Path
import re

from sat_weighted import WeightedEncoding
from verify_weighted import verify_weighted_data


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def audit():
    root = Path(__file__).parent
    path = root / "weighted_multicycle_target.json"
    record = json.loads(path.read_text())
    assert "finished_utc" in record and record["solver_calls"] == 1
    assert record["n"] == 24 and record["r"] == 7 and record["target_n"] == 77 and record["girth"] == 12
    assert record["limit"] == {"solver_wall_seconds": 30, "external_wall_seconds": 32, "cpu_process_count": 1}
    assert record["seed"] == 240712 and not record["restart_authorized"]
    for name, expected in record["source_sha256"].items():
        assert digest((root / name).read_bytes()) == expected
    encoding = WeightedEncoding(24, 7, 77, 12, topological=False)
    assert encoding.metadata() == record["encoding"]
    assert not encoding.fixed_rows and encoding.fixed_weights is None
    assert not encoding.topological and not record["encoding"]["unweighted_degree_constraints"]
    cycles = [list(range(12)), list(range(12, 24))]
    assert record["forced_cycles"] == cycles
    cnf_compressed = (root / record["cnf_file"]).read_bytes()
    assert digest(cnf_compressed) == record["compressed_cnf_sha256"]
    cnf = gzip.decompress(cnf_compressed)
    assert digest(cnf) == record["cnf_sha256"]
    lines = iter(cnf.decode("ascii").splitlines())
    assert next(lines).strip() == "p cnf 41277 172602"
    count = 0
    for clause in encoding.clauses():
        assert tuple(map(int, next(lines).split())) == (*clause, 0)
        count += 1
    for i in range(12):
        assert tuple(map(int, next(lines).split())) == (encoding.edges[12 + i, 12 + (i + 1) % 12], 0)
        count += 1
    assert next(lines, None) is None and count == record["clauses"] == 172602
    logs = {}
    for label in ("stdout", "stderr"):
        raw = (root / record[label + "_file"]).read_bytes()
        assert digest(raw) == record[label + "_sha256"]
        logs[label] = raw.decode("utf-8")
    if "proof_file" in record:
        raw = (root / record["proof_file"]).read_bytes()
        assert digest(raw) == record["compressed_proof_sha256"]
        proof = gzip.decompress(raw)
        assert digest(proof) == record["proof_sha256"] and len(proof) == record["proof_bytes"]
    assert record["command"][0] == record["solver"]
    assert record["command"][1:4] == ["--seed=240712", "-t", "30"]
    witness_checked = False
    if record["status"] == "unknown":
        assert not record["unsat_independently_checked"]
        assert "adjacency" not in record and "weights" not in record
        assert record["solver_returncode"] in (0, None)
        assert record["stop_reason"] in ("solver_time_limit", "external_wall_limit")
        if record["solver_returncode"] == 0:
            assert re.search(r"^[cs] UNKNOWN$", logs["stdout"], flags=re.MULTILINE)
        assert "s SATISFIABLE" not in logs["stdout"] and "s UNSATISFIABLE" not in logs["stdout"]
    elif record["status"] == "sat_constructed_and_independently_verified":
        adjacency, weights = encoding.decode(logs["stdout"])
        assert adjacency == record["adjacency"] and weights == record["weights"]
        assert all(cycle[(i + 1) % 12] in adjacency[u] for cycle in cycles for i, u in enumerate(cycle))
        verified = verify_weighted_data({"n": 24, "adjacency": adjacency, "weights": weights,
                                         "r": 7, "target_n": 77, "girth": 12}, pad=True)
        assert verified == record["independent_verification"]
        assert verified["valid_construction"] and verified["meets_required_girth"]
        assert verified["satisfies_declared_model"] and verified["is_target_counterexample"]
        witness_checked = True
    else:
        raise AssertionError("This no-solver artifact audit requires separate review of a proof or solver error")
    statistics = {}
    for label in ("conflicts", "decisions", "propagations"):
        matches = re.findall(r"^c\s+" + label + r":\s+(\d+)", logs["stdout"], flags=re.MULTILINE)
        if matches:
            statistics[label] = int(matches[-1])
    return {"verified": True, "record_sha256": digest(path.read_bytes()),
            "verifier_source_sha256": digest(Path(__file__).read_bytes()),
            "status": record["status"], "solver_calls_repeated": 0,
            "formula_rebuilt_clause_by_clause": True, "variables": encoding.variables, "clauses": count,
            "all_source_and_artifact_hashes_match": True, "forced_cycles": cycles,
            "solver_statistics": statistics, "counterexample_independently_verified": witness_checked,
            "incomplete_solver_trace_retained": record["status"] == "unknown" and "proof_file" in record,
            "unsat_certificate_available": False,
            "scope": "Exact two-cycle formula and recorded bounded outcome; UNKNOWN excludes no graph family."}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("weighted_multicycle_target_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
