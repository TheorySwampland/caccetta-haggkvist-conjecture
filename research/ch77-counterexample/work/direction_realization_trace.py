"""Check one candidate restricted refutation extracted from the UNKNOWN trace.

No SAT solver is called. The original trace is augmented by one empty clause
and checked against the original CNF plus one selector disjunction.
"""

from hashlib import sha256
import gzip
import json
from pathlib import Path
import subprocess
import tempfile
import time


HERE = Path(__file__).resolve().parent
CHECKER = Path('/Users/Reiko/.local/bin/drat-trim')


def raw_artifact(name):
    path = HERE / name
    if path.exists():
        return path.read_bytes()
    return gzip.decompress(path.with_suffix(path.suffix + '.gz').read_bytes())


def scan(data):
    offset = records = additions = deletions = empty = maximum = 0
    units = []
    while offset < len(data):
        start = offset
        action = data[offset]
        assert action in (97, 100)
        offset += 1
        clause = []
        while True:
            encoded = shift = 0
            literal_start = offset
            while True:
                assert offset < len(data), 'Truncated varint or missing clause terminator'
                byte = data[offset]
                offset += 1
                encoded |= (byte & 127) << shift
                if not byte & 128:
                    break
                shift += 7
                assert shift <= 28
            assert offset - literal_start == max(1, (encoded.bit_length() + 6) // 7)
            if encoded == 0:
                break
            variable = encoded >> 1
            assert variable > 0
            maximum = max(maximum, variable)
            clause.append(-variable if encoded & 1 else variable)
        records += 1
        additions += action == 97
        deletions += action == 100
        empty += not clause
        if len(clause) == 1:
            units.append({'action': 'add' if action == 97 else 'delete',
                          'literal': clause[0], 'record': records, 'byte_offset': start})
    assert offset == len(data)
    return {'records': records, 'additions': additions, 'deletions': deletions,
            'empty_clause_records': empty, 'maximum_variable': maximum, 'units': units}


def prepare():
    target = json.loads((HERE / 'direction_realization_target.json').read_text())
    assert target['status'] == 'unknown' and not target['exclusion_certified']
    cnf = raw_artifact('direction_realization_target.cnf')
    proof = raw_artifact('direction_realization_target.drat')
    assert sha256(cnf).hexdigest() == target['artifact_sha256']['direction_realization_target.cnf']
    assert sha256(proof).hexdigest() == target['artifact_sha256']['direction_realization_target.drat']
    parsed = scan(proof)
    assert (parsed['records'], parsed['additions'], parsed['deletions']) == (1591299, 730042, 861257)
    assert parsed['empty_clause_records'] == 0 and parsed['maximum_variable'] == 171
    assert len(parsed['units']) == 43
    assert all(row['action'] == 'add' and -171 <= row['literal'] <= -91 for row in parsed['units'])
    selectors = sorted(-row['literal'] for row in parsed['units'])
    assert len(set(selectors)) == 43
    header, body = cnf.split(b'\n', 1)
    assert header == b'p cnf 171 274260'
    lines = body.splitlines()
    assert len(lines) == 274260 and all(line.endswith(b' 0') for line in lines)
    assert not any(len(line.split()) == 2 for line in lines)
    additional = (' '.join(map(str, selectors)) + ' 0\n').encode('ascii')
    strengthened = b'p cnf 171 274261\n' + body + additional
    augmented = proof + b'a\x00'
    branches = target['target_encoding']['branches']
    spectra = [int(branches[s - 91]['label'].removeprefix('frozen_spectrum_')) for s in selectors]
    return strengthened, augmented, {
        'original_solver_status': 'unknown', 'original_target_calls': 1,
        'new_target_solver_calls': 0, 'original_trace_scan': parsed,
        'selector_disjunction': selectors, 'frozen_spectrum_indices': spectra,
        'strengthened_formula': {'variables': 171, 'clauses': 274261,
                                'bytes': len(strengthened), 'sha256': sha256(strengthened).hexdigest(),
                                'recipe': 'Original CNF body, with header clause count increased by one and the recorded selector disjunction appended.'},
        'augmented_proof': {'bytes': len(augmented), 'sha256': sha256(augmented).hexdigest(),
                            'appended_hex': '6100',
                            'recipe': 'Exact original binary trace followed by the two bytes encoding addition of the empty clause.'},
        'scope': 'Only a successful complete proof check against the strengthened formula excludes the recorded43 spectra. The original81-branch solver status remains UNKNOWN.',
        'rat_caveat': 'RAT additions preserve satisfiability and need not be original logical consequences. Added input clauses can invalidate earlier RAT steps; all steps must be checked anew.',
        'binary_format_source': 'https://github.com/marijnheule/drat-trim/blob/2e3b2dc0ecf938addbd779d42877b6ed69d9a985/README.md#binary-drat-format',
        'source_sha256': {name: sha256((HERE / name).read_bytes()).hexdigest() for name in (
            'direction_realization_trace.py', 'direction_realization_target.json', 'direction_realization.py')},
        'original_artifact_sha256': {name: target['artifact_sha256'][name] for name in (
            'direction_realization_target.cnf', 'direction_realization_target.drat')}}


def run():
    report_path = HERE / 'direction_realization_trace.json'
    log_path = HERE / 'direction_realization_trace.log'
    if report_path.exists() or log_path.exists():
        raise RuntimeError('This fixed certificate check has already been attempted')
    started = time.monotonic()
    cnf, proof, result = prepare()
    result.update({'status': 'proof_check_running', 'exclusion_certified': False,
                   'preparation_seconds': round(time.monotonic() - started, 6),
                   'proof_check_calls': 1, 'checker_seconds_limit': 120, 'external_seconds_limit': 122,
                   'checker_binary_sha256': sha256(CHECKER.read_bytes()).hexdigest()})

    def save():
        report_path.write_text(json.dumps(result, indent=2) + '\n')

    save()
    with tempfile.TemporaryDirectory(prefix='ch77-trace-certificate-', dir='/private/tmp') as directory:
        temporary = Path(directory)
        cnf_path, proof_path = temporary / 'restricted.cnf', temporary / 'augmented.drat'
        cnf_path.write_bytes(cnf)
        proof_path.write_bytes(proof)
        command = [str(CHECKER), str(cnf_path), str(proof_path), '-t', '120']
        result['checker_command'] = command
        check_started = time.monotonic()
        with log_path.open('x') as log:
            try:
                completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=122)
                result['checker_returncode'] = completed.returncode
                result['external_timeout'] = False
            except subprocess.TimeoutExpired:
                result['checker_returncode'] = None
                result['external_timeout'] = True
        result['checker_seconds'] = round(time.monotonic() - check_started, 6)
    text = log_path.read_text()
    result['log_sha256'] = sha256(log_path.read_bytes()).hexdigest()
    passed = not result['external_timeout'] and result['checker_returncode'] == 0 and 's VERIFIED' in text
    result['status'] = 'restricted_unsat_proof_checked' if passed else 'restricted_proof_not_verified'
    result['exclusion_certified'] = passed
    save()
    return result


if __name__ == '__main__':
    result = run()
    print(json.dumps({key: result[key] for key in (
        'status', 'exclusion_certified', 'checker_seconds', 'frozen_spectrum_indices')}, indent=2))
