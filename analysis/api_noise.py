"""Exact fixed-bank no-group-difference reference for saved API choices.

Relabel only within model/pair/display-order strata, retaining five answers
per group. Integer allocation counts avoid Monte Carlo and quantile rounding.
The reference assumes exchangeability across the compared groups and phases,
and independent stratum relabelings. It is not an effect confidence interval.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import comb
from . import api_models


@lru_cache(maxsize=11)
def _allocation_weights(total_left):
    """Count labelled five-of-ten allocations for each possible left count."""
    return tuple((x, comb(total_left, x) * comb(10-total_left, 5-x))
                 for x in range(max(0, total_left-5), min(5, total_left)+1))


@lru_cache(maxsize=121)
def _pair_weights(total_ab, total_ba):
    counts = Counter()
    for x, nx in _allocation_weights(total_ab):
        for y, ny in _allocation_weights(total_ba):
            counts[abs(2*(x+y) - total_ab-total_ba)] += nx*ny
    return tuple(sorted(counts.items()))


def mad_reference(pair_counts):
    """Reference summary from (zero_AB, zero_BA, one_AB, one_BA) win counts.

    Each count is a canonical-left count among five accepted answers. Orders
    are averaged before absolute differences. Pair weights are then convolved;
    their integer coefficients count all independent within-stratum relabelings.
    Every reported MAD is a fraction in [0, 1], not percentage points.
    """
    pair_counts = list(pair_counts)
    if not pair_counts:
        raise ValueError('At least one pair is required')
    for row in pair_counts:
        if (not isinstance(row, (tuple, list)) or len(row) != 4
                or any(type(x) is not int or not 0 <= x <= 5 for x in row)):
            raise ValueError('Each pair needs four integer left-win counts in [0, 5]')
    weights = {0: 1}
    observed_units = 0
    for a_ab, a_ba, b_ab, b_ba in pair_counts:
        observed_units += abs(a_ab+a_ba-b_ab-b_ba)
        next_weights = Counter()
        for previous, n_previous in weights.items():
            for units, count in _pair_weights(a_ab+b_ab, a_ba+b_ba):
                next_weights[previous+units] += n_previous * count
        weights = next_weights
    total = sum(weights.values())
    denominator = 10 * len(pair_counts)
    if total != comb(10, 5)**(2*len(pair_counts)) or observed_units not in weights:
        raise ValueError('Conditional allocation support/count invariant failed')

    def quantile(percent):
        cumulative = 0
        for units, count in sorted(weights.items()):
            cumulative += count
            if cumulative * 100 >= percent * total:
                return units / denominator
        raise ValueError('Conditional reference is not normalized')

    return dict(n_pairs=len(pair_counts), n_strata=2*len(pair_counts),
                observed_mad=observed_units/denominator,
                reference_mean_mad=sum(k*v for k,v in weights.items())/(denominator*total),
                reference_median_mad=quantile(50), reference_p95_mad=quantile(95),
                reference_support_size=len(weights))


def analyze(rows, models) -> dict:
    """Calibrate 120 persona, 96 framing and 16 attribution contrasts for 8 APIs.

    Existing complete-data validation and artwork canonicalization are reused.
    The benchmark never changes the original .20 practical movement reference,
    introduces a significance/retention classification, or subtracts noise MAD
    from the descriptive effect. Collection-source IDs accompany each contrast.
    """
    rows = list(rows)
    systems, votes = api_models._validated_votes(rows, models)
    sources = defaultdict(set)
    for row in rows:
        sources[row['model_id'], row['profile'], row['condition']].add(row['source_id'])
    contrasts = []

    def add(system, kind, zero_profile, zero_condition, one_profile, one_condition):
        counts = []
        for pair in api_models.EXPECTED_PAIRS:
            counts.append(tuple(sum(votes[system, p, c, pair, order])
                                for p, c in ((zero_profile, zero_condition),
                                             (one_profile, one_condition))
                                for order in api_models.ORIENTATIONS))
        contrasts.append(dict(
            system_id=system, contrast_kind=kind,
            reference_profile=zero_profile, reference_condition=zero_condition,
            comparison_profile=one_profile, comparison_condition=one_condition,
            reference_source_ids='|'.join(sorted(sources[system, zero_profile, zero_condition])),
            comparison_source_ids='|'.join(sorted(sources[system, one_profile, one_condition])),
            **mad_reference(counts)))

    for system, condition in product(systems, api_models.CONDITIONS):
        for profile in api_models.PROFILES[1:]:
            add(system, 'persona_vs_bare', 'bare', condition, profile, condition)
        for profile in api_models.PROFILES[2:]:
            add(system, 'role_vs_attentive', 'attentive-viewer', condition, profile, condition)
    for system, condition in product(systems, ('correct', 'permuted')):
        add(system, 'attribution_vs_anonymous', 'bare', 'anonymous', 'bare', condition)
    return dict(
        method='exact_pair_order_conditional_relabeling',
        scope='Fixed recorded pairs; conditional no-group-difference reference MADs',
        repetitions_per_group_per_stratum=5,
        practical_mad_reference=api_models.THRESHOLD,
        quantile_definition='Smallest support value with cumulative probability >= .95',
        assumptions=[
            'Accepted responses are exchangeable under no group difference within each model/pair/display-order stratum.',
            'Independent stratum relabelings define the joint reference distribution.',
            'Exchangeability includes stability across recorded collection phases; phase/backend drift is not separated from group effects.'
        ],
        interpretation='Reference distributions, not confidence intervals for effects, new significance gates, or training-run uncertainty.',
        comparison_counts=dict(sorted(Counter(r['contrast_kind'] for r in contrasts).items())),
        contrasts=contrasts)
