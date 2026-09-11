"""Losslessly archive the completed paired trace and retain small metadata."""

import gzip
import hashlib
import json
from pathlib import Path
import shutil


def summarize(record, raw, archive):
    result = {key: value for key, value in record.items() if key != "run"}
    result["run"] = [{**{key: value for key, value in run.items() if key != "trace"},
                      "trace_event_count": len(run["trace"])} for run in record["run"]]
    result["trace_archive"] = {"file": "partial_owner_search_pilot.json.gz",
                               "raw_sha256": hashlib.sha256(raw).hexdigest(),
                               "gzip_sha256": hashlib.sha256(archive).hexdigest(),
                               "raw_bytes": len(raw), "gzip_bytes": len(archive),
                               "encoding": "Original UTF-8 pilot JSON bytes; gzip filename empty and mtime zero",
                               "archive_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    return result


def archive():
    path = Path(__file__).with_name("partial_owner_search_pilot.json")
    raw = path.read_bytes()
    record = json.loads(raw)
    if "trace_archive" in record:
        raise ValueError("the raw trace has already been archived")
    destination = path.with_suffix(".json.gz")
    with destination.open("wb") as stream:
        with gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0) as compressed:
            compressed.write(raw)
    compressed = destination.read_bytes()
    assert gzip.decompress(compressed) == raw
    summary = summarize(record, raw, compressed)
    temporary = Path("/private/tmp") / ("ch77-partial-owner-pilot-" + hashlib.sha256(raw).hexdigest() + ".json")
    if temporary.exists():
        raise ValueError("refuse to replace an existing raw archive backup")
    shutil.move(str(path), temporary)
    path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({"archive": destination.name, "raw_backup": str(temporary),
                      "raw_sha256": summary["trace_archive"]["raw_sha256"],
                      "gzip_sha256": summary["trace_archive"]["gzip_sha256"],
                      "metadata_bytes": path.stat().st_size,
                      "archive_bytes": len(compressed)}, indent=2))


if __name__ == "__main__":
    archive()
