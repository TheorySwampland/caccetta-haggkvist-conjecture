"""One externally bounded execution of the frozen majority diagnostic."""

from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import subprocess
from time import perf_counter

HERE = Path(__file__).resolve().parent


def run():
    record_path = HERE / 'direction_majority_run.json'
    model_path = HERE / 'direction_majority.json'
    log_path = HERE / 'direction_majority_run.log'
    if model_path.exists() or log_path.exists():
        raise FileExistsError('An artifact from this fixed diagnostic already exists.')
    command = ['uv', 'run', '/usr/local/bin/sage', '-python', 'work/direction_majority.py', '--run']
    data = {'status': 'started', 'command': command, 'external_seconds_limit': 60,
            'automatic_restart': False,
            'source_sha256': {name: sha256((HERE / name).read_bytes()).hexdigest()
                              for name in ['direction_majority_run.py', 'direction_majority.py',
                                           'direction_construction_proposal.md']}}
    with record_path.open('x') as handle:
        handle.write(json.dumps(data, indent=2) + '\n')
    environment = os.environ.copy()
    environment.update({'DOT_SAGE': '/private/tmp/ch77-majority-sage',
                        'UV_CACHE_DIR': '/private/tmp/ch77-uv-cache',
                        'PYTHONPYCACHEPREFIX': '/private/tmp/ch77-pycache',
                        'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'})
    started = perf_counter()
    with log_path.open('xb') as output:
        try:
            process = subprocess.Popen(command, cwd=HERE.parent, env=environment,
                                       stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        except OSError as exc:
            data.update({'status': 'launch_failure', 'error': str(exc),
                         'wall_seconds': round(perf_counter() - started, 6),
                         'external_timeout': False, 'returncode': None})
            record_path.write_text(json.dumps(data, indent=2) + '\n')
            print(json.dumps(data))
            return
        data['process_pid'] = process.pid
        record_path.write_text(json.dumps(data, indent=2) + '\n')
        try:
            process.wait(timeout=60)
            data['external_timeout'] = False
        except subprocess.TimeoutExpired:
            data['external_timeout'] = True
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        data['returncode'] = process.returncode
    data['wall_seconds'] = round(perf_counter() - started, 6)
    data['log_sha256'] = sha256(log_path.read_bytes()).hexdigest()
    if process.returncode == 0 and not data['external_timeout']:
        model = json.loads(model_path.read_text())
        data['status'] = model['status']
        data['counterexample'] = model.get('counterexample')
    else:
        data['status'] = 'external_timeout' if data['external_timeout'] else 'child_failure'
        # Preserve the supervisor as authoritative terminal evidence even if a
        # killed child left only its initial reservation or a partial JSON file.
        if model_path.exists():
            try:
                model = json.loads(model_path.read_text())
            except json.JSONDecodeError:
                model = {'status': 'partial_write', 'partial_bytes_sha256': sha256(model_path.read_bytes()).hexdigest()}
            if model.get('status') in ['started', 'partial_write']:
                model['status'] = data['status']
                model['supervisor_record'] = record_path.name
                model_path.write_text(json.dumps(model, indent=2) + '\n')
    if model_path.exists():
        data['model_record_sha256'] = sha256(model_path.read_bytes()).hexdigest()
    record_path.write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps(data))


if __name__ == '__main__':
    run()
