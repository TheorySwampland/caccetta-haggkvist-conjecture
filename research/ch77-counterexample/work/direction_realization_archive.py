"""Losslessly archive the fixed realization input and partial proof trace."""

from hashlib import sha256
import gzip
import json
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
REPORT = HERE / 'direction_realization_archive.json'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_archive():
    record = json.loads(REPORT.read_text())
    for name, expected in record['source_sha256'].items():
        assert digest(HERE / name) == expected, name
    for item in record['artifact']:
        path = HERE / item['archive']
        assert digest(path) == item['archive_sha256']
        raw = gzip.decompress(path.read_bytes())
        assert len(raw) == item['original_bytes']
        assert sha256(raw).hexdigest() == item['original_sha256']
    return record


def archive():
    if REPORT.exists():
        return verify_archive()
    terminal_path = HERE / 'direction_realization_target.json'
    terminal = json.loads(terminal_path.read_text())
    assert terminal['status'] == 'unknown'
    records, originals = [], []
    for name in ['direction_realization_target.cnf', 'direction_realization_target.drat']:
        original = HERE / name
        expected = terminal['artifact_sha256'][name]
        assert digest(original) == expected
        compressed = original.with_suffix(original.suffix + '.gz')
        if not compressed.exists():
            with original.open('rb') as source, compressed.open('xb') as destination:
                with gzip.GzipFile(filename='', mode='wb', fileobj=destination,
                                   compresslevel=9, mtime=0) as output:
                    shutil.copyfileobj(source, output)
        raw = gzip.decompress(compressed.read_bytes())
        assert sha256(raw).hexdigest() == expected and len(raw) == original.stat().st_size
        records.append({'original': name, 'original_bytes': len(raw), 'original_sha256': expected,
                        'archive': compressed.name, 'archive_bytes': compressed.stat().st_size,
                        'archive_sha256': digest(compressed), 'roundtrip_verified': True})
        originals.append(str(original))
    result = {'verified': True, 'original_terminal_report_unchanged': True,
              'format': 'gzip, level9, empty filename and mtime0',
              'artifact': records,
              'source_sha256': {name: digest(HERE / name) for name in (
                  'direction_realization_archive.py', 'direction_realization_target.json')}}
    REPORT.write_text(json.dumps(result, indent=2) + '\n')
    verify_archive()
    # Both complete archives and their round trips are verified before moving
    # the reproducible raw copies to Trash. The frozen run report is unchanged.
    subprocess.run(['/usr/bin/trash', *originals], check=True)
    return result


if __name__ == '__main__':
    result = archive()
    print(json.dumps(result, indent=2))
