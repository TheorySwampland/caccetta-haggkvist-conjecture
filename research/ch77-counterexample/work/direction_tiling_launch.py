"""One documented regular-proof-path correction, using the original fixed CNF."""

import json
from pathlib import Path

import direction_tiling_selector as fixed


HERE = Path(__file__).resolve().parent
NOTE = HERE / 'direction_tiling_launch.md'
ORIGINAL = fixed.artifact('.run.json')


def artifact(suffix):
    return HERE / ('direction_tiling_launch' + suffix)


def run():
    suffixes = ('.run.reserved.json', '.run.json', '.drat', '.solver.stdout', '.solver.stderr',
                '.proof.stdout', '.proof.stderr', '.candidate.json', '.acceptance.json')
    if any(artifact(suffix).exists() for suffix in suffixes):
        raise RuntimeError('A corrected-launch artifact exists; no further invocation is allowed')
    preparation_path, cnf_path = fixed.artifact('.prepare.json'), fixed.artifact('.cnf')
    preparation = json.loads(preparation_path.read_text())
    review = json.loads(fixed.REVIEW.read_text())
    original = json.loads(ORIGINAL.read_text())
    hashes = fixed.source_hashes()
    if preparation['source_sha256'] != hashes or original['source_sha256'] != hashes:
        raise ValueError('An original reviewed source changed')
    if preparation['pysat_version'] != fixed.pysat.__version__ or preparation['target_solver_calls'] != 0:
        raise ValueError('Preparation environment or initial call count differs')
    if review.get('verified_preparation') is not True or review.get('preparation_sha256') != fixed.digest(preparation_path):
        raise ValueError('Independent review does not bind the original preparation')
    for name, expected in review['source_sha256'].items():
        if fixed.digest(HERE.parent / name) != expected:
            raise ValueError(('An independent-check source changed', name))
    hashes.update(review['source_sha256'])
    if original['preparation_sha256'] != fixed.digest(preparation_path) or original['independent_review_sha256'] != fixed.digest(fixed.REVIEW):
        raise ValueError('The original launch bindings changed')
    if preparation['dimacs_sha256'] != fixed.digest(cnf_path):
        raise ValueError('The original formula changed')
    for name, expected in original['artifact_sha256'].items():
        if fixed.digest(HERE / name) != expected:
            raise ValueError(('An original launch artifact changed', name))
    prior = original['solver']
    if original['status'] != 'operational_failure' or original['target_solver_calls'] != 1 or prior['returncode'] != 1 or prior['external_timeout']:
        raise ValueError('The original launch is not the documented pre-search failure')
    if prior['command'][-1] != '/dev/fd/3' or fixed.artifact('.solver.stdout').read_bytes() or fixed.artifact('.drat').read_bytes():
        raise ValueError('The original proof-path failure evidence differs')
    if fixed.artifact('.solver.stderr').read_text() != "cadical: error: DRAT proof file '/dev/fd/3' not writable\n":
        raise ValueError('The original launch failed for a different reason')
    for path, key in ((fixed.SOLVER, 'solver_binary_sha256'), (fixed.CHECKER, 'proof_checker_binary_sha256')):
        if fixed.digest(path) != original[key]:
            raise ValueError('A prescribed solver or checker binary changed')
    hashes.update({str(path.relative_to(HERE.parent)): fixed.digest(path) for path in (Path(__file__).resolve(), NOTE)})
    result = {'schema_version': 1, 'status': 'reserved', 'target_solver_calls': 0,
              'original_process_invocations': 1, 'process_invocations_total': 1,
              'prior_launch_started_search': False, 'maximum_actual_search_trials': 1,
              'automatic_restart': False, 'counterexample': False, 'exclusion_certified': False,
              'source_sha256': hashes, 'original_launch_sha256': fixed.digest(ORIGINAL),
              'preparation_sha256': fixed.digest(preparation_path), 'independent_review_sha256': fixed.digest(fixed.REVIEW),
              'solver_binary_sha256': fixed.digest(fixed.SOLVER), 'proof_checker_binary_sha256': fixed.digest(fixed.CHECKER),
              'artifact_sha256': {cnf_path.name: fixed.digest(cnf_path)}}
    fixed.write_json(artifact('.run.reserved.json'), result)
    try:
        proof_path = artifact('.drat')
        # Atomically claim this regular file; CaDiCaL writes only this owned empty inode.
        with proof_path.open('xb'):
            pass
        command = [str(fixed.SOLVER), '-q', '-t', '10', str(cnf_path), str(proof_path)]
        result.update({'target_solver_calls': 1, 'process_invocations_total': 2})
        result['solver'] = fixed.bounded_process(command, artifact('.solver.stdout'), artifact('.solver.stderr'), 12)
        result['solver'].update({'internal_seconds_limit': 10, 'proof_artifact': proof_path.name})
        result['status'] = 'unknown'
        stdout = artifact('.solver.stdout').read_text(errors='replace')
        solver = result['solver']
        statuses = {line.strip() for line in stdout.splitlines() if line.startswith('s ')}
        if not solver['external_timeout'] and solver['returncode'] == 10 and statuses == {'s SATISFIABLE'}:
            values = fixed.parse_witness(stdout, preparation['variables'])
            with cnf_path.open() as handle:
                for line in handle:
                    if line.startswith(('p', 'c')):
                        continue
                    literals = list(map(int, line.split()))
                    if not literals or literals[-1] != 0 or not any(values[abs(lit)] == (lit > 0) for lit in literals[:-1]):
                        raise ValueError('Solver witness fails an original DIMACS clause')
            accepted = fixed.decode(preparation, [t for t in range(fixed.N) if values[t + 1]])
            fixed.write_json(artifact('.candidate.json'), accepted['graph'])
            fixed.write_json(artifact('.acceptance.json'), accepted)
            result.update({'status': 'sat_independently_verified', 'selected_labels': accepted['graph']['selected_labels'],
                           'actual_girth': accepted['verification']['bfs_girth'],
                           'ordinary_cover_optimum': accepted['uniform_cover']['ordinary_cover_optimum'],
                           'counterexample': accepted['verification']['is_counterexample']})
        elif not solver['external_timeout'] and solver['returncode'] == 20 and statuses == {'s UNSATISFIABLE'}:
            command = [str(fixed.CHECKER), str(cnf_path), str(proof_path), '-t', '15']
            result['proof_check'] = fixed.bounded_process(command, artifact('.proof.stdout'), artifact('.proof.stderr'), 17)
            result['proof_check']['internal_seconds_limit'] = 15
            checked = result['proof_check']
            log = artifact('.proof.stdout').read_text(errors='replace') + artifact('.proof.stderr').read_text(errors='replace')
            certified = not checked['external_timeout'] and checked['returncode'] == 0 and 's VERIFIED' in {line.strip() for line in log.splitlines()}
            result.update({'status': 'unsat_proof_checked' if certified else 'unsat_proof_not_verified', 'exclusion_certified': certified})
        elif not solver['external_timeout'] and solver['returncode'] != 0:
            result.update({'status': 'operational_failure', 'failure': 'Unexpected solver return code or inconsistent status line'})
    except Exception as error:
        result.update({'status': 'operational_failure', 'failure': {'type': type(error).__name__, 'message': str(error)}})
    finally:
        for suffix in suffixes:
            path = artifact(suffix)
            if path.is_file() and suffix != '.run.json':
                result['artifact_sha256'][path.name] = fixed.digest(path)
        fixed.write_json(artifact('.run.json'), result)
    return result


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
