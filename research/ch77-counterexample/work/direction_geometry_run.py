"""Record bounded execution of the fixed geometry diagnostic, one phase at a time."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


UNIT = Path(__file__).resolve().parent.parent
WORK = UNIT / "work"
MODEL = "work/direction_geometry.model.json"
CONTROL = "work/direction_geometry.control"
CANDIDATE = "work/direction_geometry.search"
GENERATOR = "work/direction_geometry.py"
INDEPENDENT = "work/direction_geometry_independent.py"
PHASES = {
    "prepare": (15, [GENERATOR, "prepare", "--output", MODEL]),
    "control": (15, [GENERATOR, "control", "--model", MODEL, "--output", CONTROL]),
    "control_check": (15, [INDEPENDENT, "--model", MODEL,
                           "--graph", CONTROL + ".graph.json",
                           "--coloring", CONTROL + ".candidate.json",
                           "--output", CONTROL + ".independent.json"]),
    "control_reconstruction": (15, [GENERATOR, "check", "--model", MODEL,
                                    "--candidate", CONTROL + ".candidate.json",
                                    "--output", CONTROL + ".check.json"]),
    "control_verify": (15, ["work/verify.py", CONTROL + ".graph.json",
                            "--output", CONTROL + ".verify.json"]),
    "search": (45, [GENERATOR, "search", "--model", MODEL, "--output", CANDIDATE]),
    "replay": (50, [GENERATOR, "check", "--model", MODEL,
                    "--candidate", CANDIDATE + ".candidate.json",
                    "--trace", CANDIDATE + ".trace.json",
                    "--output", CANDIDATE + ".check.json"]),
    "candidate_check": (15, [INDEPENDENT, "--model", MODEL,
                             "--graph", CANDIDATE + ".graph.json",
                             "--coloring", CANDIDATE + ".candidate.json",
                             "--output", CANDIDATE + ".independent.json"]),
    "candidate_verify": (15, ["work/verify.py", CANDIDATE + ".graph.json",
                              "--output", CANDIDATE + ".verify.json"]),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=PHASES)
    args = parser.parse_args()
    timeout, command = PHASES[args.phase]
    prefix = WORK / ("direction_geometry." + args.phase + ".run")
    record_path = Path(str(prefix) + ".json")
    stdout_path = Path(str(prefix) + ".stdout.log")
    stderr_path = Path(str(prefix) + ".stderr.log")
    sources = ["work/direction_geometry.py", "work/direction_geometry_protocol.md",
               "work/direction_geometry_independent.py", "work/direction_geometry_run.py",
               "work/verify.py", "pyproject.toml", "uv.lock"]
    before = {name: digest(UNIT / name) for name in sources}
    record = {
        "schema_version": 1, "phase": args.phase, "status": "starting",
        "command": [sys.executable] + command, "cwd": str(UNIT),
        "external_timeout_seconds": timeout, "python_version": sys.version,
        "started_at_utc": now(), "source_sha256": before,
    }
    if args.phase != "prepare":
        record["model_sha256"] = digest(UNIT / MODEL)
    if args.phase == "search":
        control_check = WORK / "direction_geometry.control.independent.json"
        checked = json.loads(control_check.read_text())
        if checked["status"] != "verified":
            raise ValueError("The fixed control has not passed independent acceptance")
        record["control_check_sha256"] = digest(control_check)
    # An existing phase record is preserved; this runner never silently replaces it.
    with record_path.open("x") as stream:
        json.dump(record, stream, indent=2, sort_keys=True)
        stream.write("\n")
    started = perf_counter()
    try:
        process = subprocess.run([sys.executable] + command, cwd=UNIT,
                                 capture_output=True, timeout=timeout, check=False)
        stdout, stderr = process.stdout, process.stderr
        record.update(status="completed" if process.returncode == 0 else "failed",
                      returncode=process.returncode, external_timeout=False)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        record.update(status="external_timeout", returncode=None, external_timeout=True)
    record["elapsed_seconds"] = perf_counter() - started
    record["finished_at_utc"] = now()
    stdout_path.write_bytes(stdout)
    stderr_path.write_bytes(stderr)
    record["stdout_sha256"] = digest(stdout_path)
    record["stderr_sha256"] = digest(stderr_path)
    record["sources_unchanged"] = all(digest(UNIT / name) == value for name, value in before.items())
    if not record["sources_unchanged"]:
        record["status"] = "source_changed_during_phase"
    record_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"phase": args.phase, "status": record["status"],
                      "elapsed_seconds": record["elapsed_seconds"],
                      "record": str(record_path)}))
    return 0 if record["status"] == "completed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
