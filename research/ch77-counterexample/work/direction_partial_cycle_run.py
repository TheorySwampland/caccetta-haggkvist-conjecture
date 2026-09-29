"""One bounded partial-cycle control/target comparison; no automatic retry."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import time


MIB = 1024 * 1024


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(MIB), b''):
            h.update(chunk)
    return h.hexdigest()


def publish(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')


def verify_freeze(freeze):
    for name, expected in freeze['sources'].items():
        if digest(name) != expected:
            raise ValueError(f'changed frozen source: {name}')


def inventory(archive):
    result = {str(p.relative_to(archive)): digest(p)
              for p in sorted(archive.rglob('*'))
              if p.is_file() and p != archive / 'inventory.json'}
    temporary = archive / 'inventory.next'
    publish(temporary, result)
    os.replace(temporary, archive / 'inventory.json')


def bytes_under(path):
    return sum(p.stat().st_size for p in path.rglob('*') if p.is_file())


def run_child(command, directory, archive, seconds, phase_deadline, cap):
    """Supervise one process group, retain raw bytes, and always reap it."""
    start = time.monotonic()
    stop = None
    signals = []
    peak_directory = peak_archive = 0
    caught = None
    with (directory / 'stdout.txt').open('xb') as stdout, (directory / 'stderr.txt').open('xb') as stderr:
        child = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            while child.poll() is None:
                now = time.monotonic()
                size = bytes_under(directory)
                total = bytes_under(archive)
                peak_directory = max(peak_directory, size)
                peak_archive = max(peak_archive, total)
                if now >= phase_deadline:
                    stop = 'phase_wall_cap'
                elif now - start > seconds:
                    stop = 'process_wall_cap'
                elif size > cap or total > 192 * MIB:
                    stop = 'archive_cap'
                if stop:
                    break
                time.sleep(0.05)
        except BaseException as error:
            caught = {'type': type(error).__name__, 'message': str(error)}
            stop = 'phase_wall_cap' if isinstance(error, TimeoutError) else 'interrupted'
        finally:
            if stop is not None:
                # The stopped phase cannot continue. Do not let its alarm
                # interrupt TERM/KILL/reaping or publication of process.json.
                signal.alarm(0)
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGTERM)
                    signals.append('TERM')
                except ProcessLookupError:
                    pass
                try:
                    child.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                        signals.append('KILL')
                    except ProcessLookupError:
                        pass
                    child.wait(timeout=2)
            else:
                child.wait()
    peak_directory = max(peak_directory, bytes_under(directory))
    peak_archive = max(peak_archive, bytes_under(archive))
    if stop is None and (peak_directory > cap or peak_archive > 192 * MIB):
        stop = 'archive_cap'
    result = {'command': command, 'pid': child.pid, 'returncode': child.returncode,
            'stop_reason': stop, 'signals': signals, 'reaped': child.poll() is not None,
            'wall_seconds': time.monotonic() - start,
            'observed_directory_bytes': peak_directory,
            'observed_archive_bytes': peak_archive, 'interruption': caught}
    publish(directory / 'process.json', result)
    return result


def native(binary, directory, archive, n, r, K, partial, solve_seconds, deadline, expected):
    if bytes_under(directory) > 64 * MIB or bytes_under(archive) > 192 * MIB:
        raise RuntimeError('native input exceeds archive cap before launch')
    command = [binary, 'solve', str(n), str(K), str(int(partial)),
               str(directory / 'input.cnf'), str(directory / 'reasons.jsonl'), str(solve_seconds)]
    result = run_child(command, directory, archive, 15 if expected else 60, deadline, 64 * MIB)
    result.update(n=n, r=r, K=K, partial=partial, expected=expected,
                  solve_seconds=solve_seconds)
    summaries = [json.loads(line[len('PC_RESULT '):])
                 for line in (directory / 'stdout.txt').read_text().splitlines()
                 if line.startswith('PC_RESULT ')]
    result['native'] = summaries[0] if len(summaries) == 1 else None
    publish(directory / 'record.json', result)
    summary = result['native']
    if (summary is None or summary.get('status') != result['returncode']
            or summary.get('n') != n or summary.get('K') != K
            or summary.get('partial') is not partial):
        raise RuntimeError('native result missing, inconsistent or malformed')
    return result


def encoder(freeze):
    path = freeze['encoder']
    spec = importlib.util.spec_from_file_location('partial_cycle_inherited_encoder', path)
    module = importlib.util.module_from_spec(spec)
    # dataclass inspects sys.modules during the explicitly selected model build.
    import sys
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def prepare_model(module, directory, n, r, K, method, fixed=False):
    directory.mkdir()
    start = time.monotonic()
    rows = {u: [(u + 1) % n] for u in range(n)} if fixed else {}
    model = module.Encoding(n, r, K, method=method, fixed_rows=rows, anchor=False)
    count = module.write_dimacs(directory / 'input.cnf', model, [])
    publish(directory / 'model.json', {'metadata': model.metadata(), 'clauses': count,
                                      'seconds': time.monotonic() - start,
                                      'sha256': digest(directory / 'input.cnf')})


def controls(archive, freeze):
    signal.alarm(120)
    start = time.monotonic()
    deadline = start + 120
    module = encoder(freeze)
    directory = archive / 'controls'
    directory.mkdir()
    with (directory / 'pure-input.txt').open('x') as stream:
        for K in (2, 3):
            for code in range(729):
                digits = ''.join(str(code // (3 ** i) % 3) for i in range(6))
                stream.write(f'p3_{K}_{code} 3 {K} {digits}\n')
        for K in (2, 3, 4):
            for code in range(4096):
                digits = ''.join(str(code // (2 ** i) % 2) for i in range(12))
                stream.write(f'b4_{K}_{code} 4 {K} {digits}\n')
        for n in (11, 12):
            for closing in (0, 1, 2):
                digits = ''.join(str(closing if (u, v) == (n - 1, 0) else int(v == u + 1))
                                 for u in range(n) for v in range(n) if u != v)
                stream.write(f'boundary_{n}_{closing} {n} 11 {digits}\n')
    binary = freeze['binary']
    pure = run_child([binary, 'pure', str(directory / 'pure-input.txt'),
                      str(directory / 'pure-output.jsonl')], directory, archive, 30, deadline, 64 * MIB)
    publish(directory / 'pure-record.json', pure)
    if pure['returncode'] != 0 or pure['stop_reason']:
        raise RuntimeError('pure checker control process did not complete')
    records = {}
    for name, n, K, fixed, expected in [('free4', 4, 4, False, 20),
                                      ('free5', 5, 4, False, 10),
                                      ('fixed11', 11, 11, True, 20),
                                      ('fixed12', 12, 11, True, 10)]:
        target = directory / name
        prepare_model(module, target, n, 1, K, 'cuts', fixed)
        result = native(binary, target, archive, n, 1, K, True, 10, deadline, expected)
        records[name] = result
        if result['returncode'] != expected or result['stop_reason']:
            raise RuntimeError(f'native control failed: {name}')
    publish(archive / 'controls.json', {'wall_seconds': time.monotonic() - start,
                                      'pure_cases': 13752, 'native_calls': 4, 'records': records})


def targets(archive, freeze, control_receipt):
    receipt = json.loads(control_receipt.read_text())
    if (not receipt['accepted'] or receipt['phase'] != 'controls'
            or Path(receipt['archive']).resolve() != archive
            or receipt['inventory_sha256'] != digest(archive / 'inventory.json')):
        raise ValueError('no matching accepted control receipt')
    # Verify every saved control artifact before permitting the new calls.
    for name, expected in json.loads((archive / 'inventory.json').read_text()).items():
        if digest(archive / name) != expected:
            raise ValueError(f'changed control artifact: {name}')
    publish(archive / 'control-acceptance-binding.json',
            {'path': str(control_receipt.resolve()), 'sha256': digest(control_receipt),
             'inventory_sha256': receipt['inventory_sha256']})
    directory = archive / 'targets'
    directory.mkdir()
    start = time.monotonic()
    signal.alarm(60)
    module = encoder(freeze)
    prepare_deadline = start + 60
    for name, method in [('partial', 'cuts'), ('static', 'power11')]:
        prepare_model(module, directory / name, 77, 7, 11, method)
        if time.monotonic() > prepare_deadline or bytes_under(archive) > 192 * MIB:
            raise RuntimeError('target preparation cap exceeded')
    prep = time.monotonic() - start
    signal.alarm(125)
    records = {}
    for name in ('partial', 'static'):
        result = native(freeze['binary'], directory / name, archive, 77, 7, 11,
                        name == 'partial', 45, time.monotonic() + 60, None)
        records[name] = result
        if result['returncode'] not in (0, 10, 20) or result['stop_reason']:
            raise RuntimeError(f'target process incomplete: {name}')
        if result['returncode'] in (10, 20):
            # Acceptance precedes any continuation after a decisive raw result.
            break
    publish(archive / 'targets.json', {'preparation_seconds': prep,
                                     'wall_seconds': time.monotonic() - start,
                                     'native_calls': len(records), 'records': records,
                                     'control_receipt': str(control_receipt.resolve())})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase', choices=('controls', 'targets'), required=True)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--freeze', type=Path)
    parser.add_argument('--controls-receipt', type=Path)
    args = parser.parse_args()
    archive = args.archive.resolve()
    if args.phase == 'controls':
        if args.freeze is None:
            parser.error('controls requires --freeze')
        archive.mkdir()
        freeze = json.loads(args.freeze.read_text())
        publish(archive / 'freeze.json', freeze)
    else:
        if args.controls_receipt is None:
            parser.error('targets requires --controls-receipt')
        freeze = json.loads((archive / 'freeze.json').read_text())
    verify_freeze(freeze)
    def alarm_handler(signum, frame):
        raise TimeoutError('phase wall alarm expired')
    signal.signal(signal.SIGALRM, alarm_handler)
    try:
        if args.phase == 'controls':
            controls(archive, freeze)
        else:
            targets(archive, freeze, args.controls_receipt)
        verify_freeze(freeze)
    except BaseException as error:
        publish(archive / f'{args.phase}-error.json',
                {'type': type(error).__name__, 'message': str(error)})
        raise
    finally:
        signal.alarm(0)
        inventory(archive)


if __name__ == '__main__':
    main()
