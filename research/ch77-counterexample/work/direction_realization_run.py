"""One fixed 30-second realization diagnostic, with exact acceptance.

Run only after the preparation, source and schedule have passed independent
review. Existing artifacts prevent an accidental second target invocation.
"""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time

from direction_realization import target_encoding


HERE = Path(__file__).resolve().parent
SOLVER = Path('/opt/homebrew/bin/cadical')
CHECKER = Path('/Users/Reiko/.local/bin/drat-trim')
STEM = HERE / 'direction_realization_target'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parse_witness(text, variables):
    values = {}
    for line in text.splitlines():
        if not line.startswith('v '):
            continue
        for token in line.split()[1:]:
            literal = int(token)
            if literal == 0:
                continue
            variable, value = abs(literal), literal > 0
            if not 1 <= variable <= variables:
                raise ValueError('Witness variable outside the declared formula')
            if variable in values and values[variable] != value:
                raise ValueError('Contradictory witness literals')
            values[variable] = value
    if set(values) != set(range(1, variables + 1)):
        raise ValueError('Solver witness is incomplete')
    return values


def run():
    report_path = STEM.with_suffix('.json')
    cnf_path = STEM.with_suffix('.cnf')
    proof_path = STEM.with_suffix('.drat')
    log_path = STEM.with_suffix('.log')
    check_path = STEM.with_suffix('.proof.log')
    candidate_path = STEM.with_suffix('.candidate.json')
    if any(path.exists() for path in (report_path, cnf_path, proof_path, log_path, check_path, candidate_path)):
        raise RuntimeError('A diagnostic artifact already exists; no automatic target rerun is allowed')
    preparation_path = HERE / 'direction_realization.json'
    preparation = json.loads(preparation_path.read_text())
    if preparation.get('verified_preparation') is not True or preparation['target_solver_calls'] != 0:
        raise ValueError('Expected the frozen verified preparation with no target solve')
    for name, expected in preparation['source_sha256'].items():
        if digest(HERE / name) != expected:
            raise ValueError(('Preparation source changed', name))
    formula = target_encoding()
    metadata = formula.metadata()
    if metadata != preparation['target_encoding']:
        raise ValueError('Regenerated target differs from the reviewed preparation')
    if not SOLVER.is_file() or not CHECKER.is_file():
        raise FileNotFoundError('The prescribed solver and proof checker must both be installed')
    with cnf_path.open('x') as handle:
        handle.writelines(formula.dimacs_lines())
    if digest(cnf_path) != metadata['dimacs_sha256']:
        raise ValueError('Written formula digest differs from the reviewed preparation')
    command = [str(SOLVER), '-q', '-t', '30', str(cnf_path), str(proof_path)]
    result = {'status': 'running', 'target_calls': 1, 'target_encoding': metadata,
              'solver_command': command, 'solver_seconds_limit': 30,
              'external_seconds_limit': 32, 'automatic_restart': False,
              'solver_version': subprocess.check_output([str(SOLVER), '--version'], text=True).strip(),
              'solver_binary_sha256': digest(SOLVER), 'proof_checker_binary_sha256': digest(CHECKER),
              'counterexample': False, 'exclusion_certified': False,
              'source_sha256': {name: digest(HERE / name) for name in (
                  'direction_realization_run.py', 'direction_realization.py', 'direction_realization.json')},
              'artifact_sha256': {cnf_path.name: digest(cnf_path)}}

    def save():
        report_path.write_text(json.dumps(result, indent=2) + '\n')

    save()
    started = time.monotonic()
    with log_path.open('x') as log:
        try:
            completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=32)
            result['solver_returncode'] = completed.returncode
            result['external_timeout'] = False
        except subprocess.TimeoutExpired:
            result['solver_returncode'] = None
            result['external_timeout'] = True
    result['solver_seconds'] = round(time.monotonic() - started, 6)
    log = log_path.read_text()
    result['artifact_sha256'][log_path.name] = digest(log_path)
    if proof_path.exists():
        result['artifact_sha256'][proof_path.name] = digest(proof_path)
        result['proof_bytes'] = proof_path.stat().st_size
    result['status'] = 'unknown'
    save()

    if not result['external_timeout'] and result['solver_returncode'] == 10 and 's SATISFIABLE' in log.splitlines():
        try:
            values = parse_witness(log, formula.variables)
            accepted = formula.decode(values, require_improvement=True)
        except Exception as error:
            result.update({'status': 'acceptance_failure',
                           'failure': {'stage': 'sat_witness_acceptance',
                                       'type': type(error).__name__, 'message': str(error)}})
            save()
            return result
        with candidate_path.open('x') as handle:
            handle.write(json.dumps(accepted, indent=2) + '\n')
        result.update({'status': 'sat_independently_verified',
                       'selected_branch': accepted['label'],
                       'feasible_cover_value': accepted['cover_value'],
                       'cover_optimality_certified': False,
                       'benchmark_improvement': accepted['benchmark_improvement'],
                       'counterexample': accepted['independent_verification']['is_counterexample']})
        result['artifact_sha256'][candidate_path.name] = digest(candidate_path)
    elif not result['external_timeout'] and result['solver_returncode'] == 20 and 's UNSATISFIABLE' in log.splitlines():
        result['status'] = 'unsat_not_yet_certified'
        save()
        if not proof_path.is_file():
            result.update({'status': 'operational_failure',
                           'failure': {'stage': 'unsat_proof', 'message': 'UNSAT has no retained proof'}})
            save()
            return result
        check_command = [str(CHECKER), str(cnf_path), str(proof_path), '-t', '120']
        check_started = time.monotonic()
        result['proof_check'] = {'command': check_command, 'seconds_limit': 120, 'external_seconds_limit': 122}
        with check_path.open('x') as log_handle:
            try:
                checked = subprocess.run(check_command, stdout=log_handle, stderr=subprocess.STDOUT, timeout=122)
                result['proof_check']['returncode'] = checked.returncode
                result['proof_check']['external_timeout'] = False
            except subprocess.TimeoutExpired:
                result['proof_check']['returncode'] = None
                result['proof_check']['external_timeout'] = True
        result['proof_check']['seconds'] = round(time.monotonic() - check_started, 6)
        check_log = check_path.read_text()
        result['artifact_sha256'][check_path.name] = digest(check_path)
        if result['proof_check']['returncode'] == 0 and 's VERIFIED' in check_log:
            result['status'] = 'unsat_proof_checked'
            result['exclusion_certified'] = True
        else:
            result['status'] = 'unsat_proof_not_verified'
    elif not result['external_timeout'] and result['solver_returncode'] in (10, 20):
        result.update({'status': 'operational_failure',
                       'failure': {'stage': 'solver_protocol',
                                   'message': 'Return code lacks the matching terminal status line'}})
    elif not result['external_timeout'] and result['solver_returncode'] != 0:
        result['status'] = 'operational_failure'
        result['failure'] = {'stage': 'solver_process', 'message': 'Unexpected solver return code'}
    save()
    return result


if __name__ == '__main__':
    result = run()
    print(json.dumps({key: result.get(key) for key in (
        'status', 'solver_seconds', 'exclusion_certified', 'counterexample', 'proof_check')}, indent=2))
