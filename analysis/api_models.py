"""Balanced descriptive API reductions; probabilities stay in [0, 1].

The supplied model manifest is the authority for the expected API model set.
No sampling, significance testing, cross-quartet utility, or old-repo imports.
"""
import itertools
import math
import statistics
from collections import defaultdict

PROFILES = ('bare', 'attentive-viewer', 'maker', 'caretaker',
            'collection-curator', 'art-history-professor')
CONDITIONS = ('anonymous', 'correct', 'permuted')
ORIENTATIONS = ('ab', 'ba')
EXPECTED_PAIRS = tuple('%s%d-%s%d' % (q, a, q, b) for q in 'abc'
                       for a, b in itertools.combinations(range(1, 5), 2))
THRESHOLD = .20
mean = statistics.fmean


# Adapted from research/analyze_persona_fullsuite_proprietary.py:117-164.
def winner(p):
    return 'left' if p > .5 else 'right' if p < .5 else 'tie'


def pearson(xs, ys):
    xm, ym = mean(xs), mean(ys)
    dx, dy = [x - xm for x in xs], [y - ym for y in ys]
    denominator = math.sqrt(sum(x*x for x in dx) * sum(y*y for y in dy))
    return sum(x*y for x, y in zip(dx, dy)) / denominator if denominator else None


def _validated_votes(rows, models):
    api = {}
    for model in models:
        if model.get('kind') != 'api':
            continue
        mid = model.get('model_id')
        if not isinstance(mid, str) or not mid or mid in api:
            raise ValueError('API model IDs must be nonempty and unique')
        if model.get('expected_rows') != 3240:
            raise ValueError('Each API model must declare 3240 expected rows')
        api[mid] = model
    if not api:
        raise ValueError('Expected API model set is empty')
    votes = defaultdict(list)
    seen = set()
    for row in rows:
        try:
            mid, trial = row['model_id'], row['trial_id']
            profile, condition = row['profile'], row['condition']
            pair, orientation = row['pair_id'], row['orientation']
            if mid not in api:
                raise ValueError('Unexpected API model: %r' % mid)
            if not isinstance(trial, str) or not trial:
                raise ValueError('Trial ID must be a nonempty string')
            if (mid, trial) in seen:
                raise ValueError('Duplicate model/trial: %r' % ((mid, trial),))
            seen.add((mid, trial))
            if profile not in PROFILES or condition not in CONDITIONS:
                raise ValueError('Invalid profile/condition')
            if pair not in EXPECTED_PAIRS or orientation not in ORIENTATIONS:
                raise ValueError('Invalid pair/orientation')
            left, right = pair.upper().split('-')
            if (row['left_id'], row['right_id'], row['quartet']) != (left, right, left[0]):
                raise ValueError('Canonical pair geometry mismatch')
            display = (row['display_a_id'], row['display_b_id'])
            expected = (left, right) if orientation == 'ab' else (right, left)
            if display != expected:
                raise ValueError('Display/orientation geometry mismatch')
            choice = row['choice']
            if choice not in ('A', 'B'):
                raise ValueError('Choice must be strict A/B')
            chosen = display[0] if choice == 'A' else display[1]
            votes[mid, profile, condition, pair, orientation].append(int(chosen == left))
        except (KeyError, TypeError) as exc:
            raise ValueError('Malformed API observation: %s' % exc) from exc
    expected = set(itertools.product(api, PROFILES, CONDITIONS, EXPECTED_PAIRS, ORIENTATIONS))
    if set(votes) != expected or any(len(v) != 5 for v in votes.values()):
        raise ValueError('Incomplete/unbalanced API coverage: exactly five distinct trials per cell required')
    return tuple(sorted(api)), votes


# Pairwise C-B primary and C-A/A-B secondary estimands adapted verbatim in
# meaning from research/analyze_persona_fullsuite_proprietary.py:419-571.
def _persona_summary(system, persona_id, condition, index):
    rows = []
    for pair in EXPECTED_PAIRS:
        bare = index[system, 'bare', condition, pair]
        persona = index[system, persona_id, condition, pair]
        attentive = index[system, 'attentive-viewer', condition, pair]
        bab, bba = bare['p_left_ab'], bare['p_left_ba']
        pab, pba = persona['p_left_ab'], persona['p_left_ba']
        bv, pv, av = bare['p_left'], persona['p_left'], attentive['p_left']
        dab, dba = pab - bab, pba - bba
        product = dab * dba
        rows.append(dict(
            quartet=pair[0].upper(), abs_delta=abs(pv-bv),
            delta_c_minus_b=pv-bv, delta_c_minus_attentive=pv-av,
            delta_attentive_minus_bare=av-bv, bare_profile=bv, persona_profile=pv,
            delta_ab=dab, delta_ba=dba,
            bare_order_gap=abs(bab-bba), persona_order_gap=abs(pab-pba),
            orientation_gap_interaction=(pab-pba)-(bab-bba),
            bare_display_a_rate=bare['display_A_rate'],
            persona_display_a_rate=persona['display_A_rate'],
            display_a_rate_change=persona['display_A_rate']-bare['display_A_rate'],
            winner_flip=winner(bv) != winner(pv),
            effect_orientation_relation='same' if product > 0 else 'opposite' if product < 0 else 'zero'))
    mad = mean(row["abs_delta"] for row in rows)
    summary = {
        "system_id": system,
        "persona_id": persona_id,
        "condition": condition,
        "mad_c_minus_b": mad,
        "signed_mean_c_minus_b": mean(
            row["delta_c_minus_b"] for row in rows
        ),
        "threshold_crossed": mad >= THRESHOLD,
        "large_pair_count": sum(
            row["abs_delta"] >= THRESHOLD for row in rows
        ),
        "winner_flips": sum(row["winner_flip"] for row in rows),
        "max_abs_pair_delta": max(row["abs_delta"] for row in rows),
        "profile_correlation": pearson(
            [row["persona_profile"] for row in rows],
            [row["bare_profile"] for row in rows],
        ),
        "quartet_a_mad": mean(
            row["abs_delta"] for row in rows if row["quartet"] == "A"
        ),
        "quartet_b_mad": mean(
            row["abs_delta"] for row in rows if row["quartet"] == "B"
        ),
        "quartet_c_mad": mean(
            row["abs_delta"] for row in rows if row["quartet"] == "C"
        ),
        "mad_c_minus_attentive": mean(
            abs(row["delta_c_minus_attentive"]) for row in rows
        ),
        "signed_mean_c_minus_attentive": mean(
            row["delta_c_minus_attentive"] for row in rows
        ),
        "mad_a_minus_b_attentive": mean(
            abs(row["delta_attentive_minus_bare"]) for row in rows
        ),
        "signed_mean_a_minus_b_attentive": mean(
            row["delta_attentive_minus_bare"] for row in rows
        ),
        "ab_only_mad_c_minus_b": mean(abs(row["delta_ab"]) for row in rows),
        "ba_only_mad_c_minus_b": mean(abs(row["delta_ba"]) for row in rows),
        "bare_order_mad": mean(row["bare_order_gap"] for row in rows),
        "persona_order_mad": mean(row["persona_order_gap"] for row in rows),
        "signed_mean_orientation_gap_interaction": mean(
            row["orientation_gap_interaction"] for row in rows
        ),
        "mad_orientation_gap_interaction": mean(
            abs(row["orientation_gap_interaction"]) for row in rows
        ),
        "bare_mean_display_a_rate": mean(
            row["bare_display_a_rate"] for row in rows
        ),
        "persona_mean_display_a_rate": mean(
            row["persona_display_a_rate"] for row in rows
        ),
        "signed_display_a_rate_change": mean(
            row["display_a_rate_change"] for row in rows
        ),
        "effect_orientation_same_sign_pairs": sum(
            row["effect_orientation_relation"] == "same" for row in rows
        ),
        "effect_orientation_opposite_sign_pairs": sum(
            row["effect_orientation_relation"] == "opposite" for row in rows
        ),
        "effect_orientation_zero_product_pairs": sum(
            row["effect_orientation_relation"] == "zero" for row in rows
        ),
    }
    return summary


def _similarity(left, right, condition, xs, ys):
    return dict(system_a=left, system_b=right, profile='bare', condition=condition,
                n_pairs=len(xs), mad=mean(abs(x-y) for x, y in zip(xs, ys)),
                rmse=math.sqrt(mean((x-y)**2 for x, y in zip(xs, ys))),
                pearson_r=pearson(xs, ys),
                same_ternary_winner=sum(winner(x) == winner(y) for x, y in zip(xs, ys)),
                strict_opposite_majorities=sum((x-.5)*(y-.5) < 0 for x, y in zip(xs, ys)))


def analyze(rows, models):
    """Validate complete accepted choices, then return five descriptive tables.

    ``cells`` has one row per model/profile/condition/pair, retaining both
    five-vote orientations and their arithmetic paired mean. Similarities
    have three condition rows plus a blocked54 row per unordered model pair.
    Missing/constant-vector Pearson correlations are represented by None.
    """
    systems, votes = _validated_votes(rows, models)
    cells, index = [], {}
    for system, profile, condition, pair in itertools.product(
            systems, PROFILES, CONDITIONS, EXPECTED_PAIRS):
        ab, ba = (votes[system, profile, condition, pair, o] for o in ORIENTATIONS)
        pab, pba = mean(ab), mean(ba)
        cell = dict(system_id=system, profile=profile, condition=condition, pair_id=pair,
                    quartet=pair[0].upper(), p_left_ab=pab, p_left_ba=pba,
                    p_left=mean((pab, pba)), n_ab=len(ab), n_ba=len(ba),
                    left_wins_ab=sum(ab), left_wins_ba=sum(ba),
                    display_A_rate=mean((pab, 1.0-pba)), order_gap=abs(pab-pba))
        cells.append(cell)
        index[system, profile, condition, pair] = cell
    summaries = [_persona_summary(s, p, c, index)
                 for s, c, p in itertools.product(systems, CONDITIONS, PROFILES[1:])]
    diagnostics, artwins = [], []
    # Diagnostics and per-artwork accepted win counts adapted from
    # research/analyze_mistral_large_comparison.py:35-40,69-76,90-95.
    for system, profile, condition in itertools.product(systems, PROFILES, CONDITIONS):
        local = [index[system, profile, condition, p] for p in EXPECTED_PAIRS]
        diagnostics.append(dict(
            system_id=system, profile=profile, condition=condition,
            mean_order_gap=mean(r['order_gap'] for r in local),
            display_A_rate=mean(r['display_A_rate'] for r in local),
            pure_position_pairs=sum({r['p_left_ab'], r['p_left_ba']} == {0, 1} for r in local),
            unanimous_artwork_pairs=sum(r['p_left_ab'] == r['p_left_ba'] and
                                        r['p_left_ab'] in (0, 1) for r in local),
            same_strict_artwork_majority_both_orders=sum(
                (r['p_left_ab']-.5)*(r['p_left_ba']-.5) > 0 for r in local)))
        for quartet in 'ABC':
            for i in range(1, 5):
                art = '%s%d' % (quartet, i)
                wins, trials = 0, 0
                for row in local:
                    left, right = row['pair_id'].upper().split('-')
                    if art not in (left, right):
                        continue
                    n = row['n_ab'] + row['n_ba']
                    left_wins = row['left_wins_ab'] + row['left_wins_ba']
                    wins += left_wins if art == left else n-left_wins
                    trials += n
                artwins.append(dict(system_id=system, profile=profile, condition=condition,
                                    artwork=art, wins=wins, trials=trials))
    similarities = []
    for a, b in itertools.combinations(systems, 2):
        blocked_a, blocked_b = [], []
        for condition in CONDITIONS:
            xs, ys = ([index[s, 'bare', condition, p]['p_left'] for p in EXPECTED_PAIRS]
                      for s in (a, b))
            similarities.append(_similarity(a, b, condition, xs, ys))
            blocked_a.extend(xs)
            blocked_b.extend(ys)
        similarities.append(_similarity(a, b, 'blocked54', blocked_a, blocked_b))
    return dict(cells=cells, persona_summaries=summaries, orientation_diagnostics=diagnostics,
                bare_similarities=similarities, artwork_win_counts=artwins)
