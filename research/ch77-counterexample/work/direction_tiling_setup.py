"""The documented, single dependency correction for fixed tiling preparation."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import subprocess
from time import perf_counter

HERE = Path(__file__).resolve().parent
PREFIX = ['uv', 'run', '--with', 'python-sat==1.9.dev15', '--with', 'six==1.17.0', 'python']
PHASES = {
    'prepare': PREFIX + ['work/direction_tiling_selector.py', 'prepare'],
    'independent': PREFIX + ['work/direction_tiling_independent.py'],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=PHASES)
    phase = parser.parse_args().phase
    prefix = HERE / ('direction_tiling_setup_' + phase)
    record_path, log_path = prefix.with_suffix('.json'), prefix.with_suffix('.log')
    record = {
        'status': 'reserved', 'phase': phase, 'command': PHASES[phase],
        'external_wall_limit_seconds': 30, 'automatic_restart': False,
        'source_sha256': {
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in ['direction_tiling_setup.py', 'direction_tiling_setup.md',
                         'direction_tiling_protocol.md', Path(PHASES[phase][7]).name]
        },
    }
    with record_path.open('x') as handle:
        handle.write(json.dumps(record, indent=2) + '\n')
    started = perf_counter()
    environment = os.environ.copy()
    environment.update({
        'UV_CACHE_DIR': '/private/tmp/ch77-uv-cache',
        'PYTHONPYCACHEPREFIX': '/private/tmp/ch77-pycache',
        'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
    })
    try:
        with log_path.open('xb') as output:
            process = subprocess.Popen(PHASES[phase], cwd=HERE.parent, env=environment,
                                       stdout=output, stderr=subprocess.STDOUT,
                                       start_new_session=True)
            record['pid'] = process.pid
            record['external_timeout'] = False
            try:
                process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                record['external_timeout'] = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            record['returncode'] = process.returncode
            record['status'] = ('timeout' if record['external_timeout'] else
                                'complete' if process.returncode == 0 else 'child_failure')
    except OSError as exc:
        record.update(status='launch_failure', error=str(exc))
    record['wall_seconds'] = round(perf_counter() - started, 6)
    if log_path.exists():
        record['log_sha256'] = sha256(log_path.read_bytes()).hexdigest()
    record_path.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))
    if record['status'] != 'complete':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
