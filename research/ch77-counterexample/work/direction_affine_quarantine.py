"""Fixed algebraic control of the proposed affine quarantine, with no graph search."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent


def report():
    started = perf_counter()
    prime, multiplier, degree, girth = 89, 2, 8, 12
    digits = list(range(degree))
    # Sumset recurrence is independent of the literal word composition below.
    sums = {0}
    levels = []
    for length in range(1, 5):
        sums = {left + multiplier ** (length - 1) * digit
                for left in sums for digit in digits}
        maximum = 7 * (2 ** length - 1)
        assert sums == set(range(maximum + 1))
        levels.append({'length': length, 'integer_translation_count': len(sums),
                       'integer_interval': [0, maximum],
                       'residue_count': len({value % prime for value in sums})})

    assert levels[-1]['residue_count'] == prime
    witnesses = {}
    fixed_counts = Counter()
    literal_translations = set()
    inverse = pow(1 - multiplier ** 4, -1, prime)
    assert inverse == 83
    for word in product(digits, repeat=4):
        slope, translation = 1, 0
        for digit in word:
            slope = multiplier * slope
            translation = multiplier * translation + digit
        assert slope == 16
        literal_translations.add(translation)
        fixed = inverse * translation % prime
        value = fixed
        for digit in word:
            value = (multiplier * value + digit) % prime
        assert value == fixed
        fixed_counts[fixed] += 1
        witnesses.setdefault(fixed, list(word))
    assert literal_translations == sums
    assert set(fixed_counts) == set(range(prime))
    assert sum(fixed_counts.values()) == degree ** 4 == 4096

    # Eleven is prime, 2 != 1, and 2^11 = 1 modulo 89.
    assert pow(multiplier, 11, prime) == 1 and multiplier != 1
    assert (multiplier ** 11 - 1) // (multiplier - 1) % prime == 0
    seconds = round(perf_counter() - started, 6)
    assert seconds < 5
    names = ['direction_affine_quarantine.py', 'direction_affine_quarantine.md']
    return {
        'status': 'verified',
        'scope': 'Algebraic audit of the single proposed (g,p,r,a,S)=(12,89,8,2,{0,...,7}) instance; no graph generation or family search.',
        'parameters': {'g': girth, 'p': prime, 'r': degree,
                       'a': multiplier, 'S': digits},
        'translation_sumset': levels,
        'fourfold_fixed_point_inverse': inverse,
        'literal_fourfold_word_count': degree ** 4,
        'fixed_point_count': len(fixed_counts),
        'fixed_point_word_multiplicity': [fixed_counts[x] for x in range(prime)],
        'one_fourfold_word_for_each_point': [witnesses[x] for x in range(prime)],
        'multiplier_order': 11,
        'quarantine_is_entire_field': True,
        'retained_vertex_count': 0,
        'nonempty_viable_support': False,
        'empty_graph_is_counterexample': False,
        'ordinary_cover_value_claimed': None,
        'general_exclusion_scope': 'Prime p, g>=3, nonempty S of size r, a nonzero and not one; p <= (g-1)r+1 implies no nonempty viable support. The complete proof is in the note; this finite control does not prove the general theorem.',
        'larger_fields_excluded': False,
        'computation': {'graph_generation': False, 'lp_calls': 0,
                        'target_solver_calls': 0, 'parameter_sweeps': 0,
                        'seconds': seconds, 'seconds_limit': 5},
        'source_sha256': {name: sha256((HERE / name).read_bytes()).hexdigest()
                          for name in names},
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--output', type=Path)
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        saved = json.loads(Path(__file__).with_suffix('.json').read_text())
        result = report()
        result['computation']['seconds'] = saved['computation']['seconds']
        assert result == saved
    else:
        with args.output.open('x') as handle:
            handle.write(json.dumps({'status': 'started'}) + '\n')
        result = report()
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified': True, 'quarantine_size': 89,
                      'retained_vertices': 0, 'literal_words': 4096,
                      'new_lp_calls': 0,
                      'seconds': result['computation']['seconds']}))
