"""Check whole-column and optimal-support eight-point transversals separately."""

from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import shutil
import subprocess
import time

from direction_constructive_check import hitting_cnf


def main():
    root = Path(__file__).parent
    input_path = root / "direction_constructive_result.json"
    source = json.loads(input_path.read_text())["main_diagnostic"][0]
    rows = source["set_system"]
    x = list(map(Fraction, source["fractional_domination"]["primal"]))
    support = [v for v, value in enumerate(x) if value > 0]
    q = lcm(*(value.denominator for value in x))
    result = {"diagnostic_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
              "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                                for name in ("direction_constructive_hitting8.py", "direction_constructive_check.py")},
              "optimal_support": support, "optimal_cover_expansion_degree": q,
              "optimal_cover_expansion_order": int(sum(x) * q), "optimal_cover_target_girth": 9,
              "case": []}
    for restriction in ("all_columns", "positive_support"):
        variables, clauses = hitting_cnf(rows, 8)
        if restriction == "positive_support":
            clauses.extend([-(v + 1)] for v in range(len(rows)) if v not in support)
        stem = root / ("direction_constructive_hitting8_" + restriction)
        cnf, proof, log = (stem.with_suffix(suffix) for suffix in (".cnf", ".drat", ".log"))
        cnf.write_text(f"p cnf {variables} {len(clauses)}\n" + "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses))
        item = {"restriction": restriction, "bound": 8, "cnf_file": cnf.name,
                "cnf_sha256": hashlib.sha256(cnf.read_bytes()).hexdigest(), "status": "unknown",
                "solver_wall_limit_seconds": 2}
        started = time.monotonic()
        with log.open("w") as stream:
            try:
                done = subprocess.run([shutil.which("cadical"), "-q", "-t", "2", str(cnf), str(proof)],
                                      stdout=stream, stderr=subprocess.STDOUT, timeout=2.1)
                item["solver_returncode"] = done.returncode
            except subprocess.TimeoutExpired:
                item["stop_reason"] = "time_limit"
        item["solver_seconds"] = round(time.monotonic() - started, 6)
        output = log.read_text()
        if item.get("solver_returncode") == 10 and "s SATISFIABLE" in output:
            positive = {int(v) for line in output.splitlines() if line.startswith("v ")
                        for v in line.split()[1:] if int(v) > 0}
            transversal = [v for v in range(len(rows)) if v + 1 in positive]
            assert len(transversal) <= 8 and all(set(row) & set(transversal) for row in rows)
            assert restriction != "positive_support" or set(transversal) <= set(support)
            item.update({"status": "transversal_independently_verified", "transversal": transversal,
                         "contained_in_optimal_support": set(transversal) <= set(support)})
        elif item.get("solver_returncode") == 20 and "s UNSATISFIABLE" in output:
            checked = subprocess.run(["/Users/Reiko/.local/bin/drat-trim", str(cnf), str(proof), "-t", "5"],
                                     text=True, capture_output=True, timeout=6)
            assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
            proof_log = stem.with_suffix(".proof.log")
            proof_log.write_text(checked.stdout + checked.stderr)
            item.update({"status": "unsat_proof_checked", "proof_file": proof.name,
                         "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
                         "proof_check_log_file": proof_log.name,
                         "proof_check_log_sha256": hashlib.sha256(proof_log.read_bytes()).hexdigest()})
        item["solver_log_file"] = log.name
        item["solver_log_sha256"] = hashlib.sha256(log.read_bytes()).hexdigest()
        result["case"].append(item)
        print(json.dumps(item), flush=True)
    (root / "direction_constructive_hitting8.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
