"""Independent exact-arithmetic oracle for the shared synthetic cluster intervals."""
from collections import Counter
from fractions import Fraction
from itertools import product
from random import Random

import pytest

from iatonoesis.selective_assurance import _intervals

KEYS = ('coverage', 'risk', 'severe_false_accept_rate')


def reference(groups, seed, draws):
    """Enumerate all small-cluster samples, then index the prescribed seed stream."""
    n = len(groups)
    assert 1 <= n <= 4  # exhaustive oracle, not a production bootstrap
    population = {}
    for picks in product(range(n), repeat=n):
        weights = Counter(picks)
        totals = [sum(groups[i][col] * weight for i, weight in weights.items())
                  for col in range(5)]
        population[picks] = tuple(Fraction(totals[a], totals[b]) if totals[b] else None
                                  for a, b in ((1, 0), (2, 1), (4, 3)))
    rng = Random(seed)
    values = [population[tuple(rng.randrange(n) for _ in range(n))]
              for _ in range(draws)] if n >= 2 else []
    result = {}
    for col, name in enumerate(KEYS):
        valid = sorted(row[col] for row in values if row[col] is not None)
        count = len(valid)
        supported = n >= 2 and 20 * count >= 19 * draws
        result[name] = dict(groups=n, draws=draws, valid_draws=count,
                            lower=float(valid[(count - 1) // 40]) if supported else None,
                            upper=float(valid[(39 * (count - 1) + 39) // 40]) if supported else None)
    return result


# Vector entries: attempts, accepted, errors, severe targets, severe false accepts.
PANELS = [
    [(1, 1, 0, 1, 0), (9, 2, 2, 4, 2), (4, 4, 1, 1, 1)],
    [(1, 0, 0, 1, 0), (5, 0, 0, 0, 0)],
    [(1, 1, 0, 0, 0), (7, 1, 1, 0, 0)],
    [(1, 0, 0, 0, 0), (2, 1, 0, 1, 0), (7, 2, 1, 1, 1), (4, 1, 1, 1, 1)],
    [(1, 1, 0, 1, 0)],
]


@pytest.mark.parametrize('groups', PANELS)
@pytest.mark.parametrize('seed,draws', [(0, 20), (17, 100), (29, 41), (113, 1000)])
def test_cluster_intervals_against_exhaustive_rational_oracle(groups, seed, draws):
    assert _intervals(groups, seed=seed, draws=draws) == reference(groups, seed, draws)


def test_exact_95_percent_support_boundary():
    groups = [(1, 0, 0, 0, 0), (3, 2, 1, 1, 1)]
    # Find deterministic small fixtures with exactly 19 or 18 defined draws.
    seeds = {}
    for seed in range(1000):
        counts = reference(groups, seed, 20)['risk']['valid_draws']
        if counts in (18, 19):
            seeds.setdefault(counts, seed)
        if len(seeds) == 2:
            break
    assert set(seeds) == {18, 19}
    for count, seed in seeds.items():
        result = _intervals(groups, seed=seed, draws=20)
        assert result == reference(groups, seed, 20)
        assert (result['risk']['lower'] is not None) == (count == 19)


def test_unequal_cluster_ratio_not_mean_of_cluster_rates():
    groups = [(1, 1, 0, 1, 0), (9, 3, 3, 3, 3)]
    # One draw containing each cluster: 3 errors / 4 accepted, not (0 + 1)/2.
    seed = next(i for i in range(100) if reference(groups, i, 1)['risk']['lower'] == .75)
    assert _intervals(groups, seed=seed, draws=1)['risk']['lower'] == .75
