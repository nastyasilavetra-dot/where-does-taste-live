"""Validated, standard-library-only reductions of normalized open-weight scores.

Numerical provenance: sigmoid, Pearson, paired content/position geometry and
continuous movement metrics adapted from research/analyze_mistral_secondary_extension.py
in raw-model-notebook. Three-way order signs and arithmetic persona summaries
follow 58-wdtl_gemma4_analysis_v1/analysis.py:142-168. No execution harness,
bootstrap or private archive access is carried into this module.
"""
import itertools
import math
import statistics as st

CONDITIONS = ('anonymous', 'correct', 'permuted')
PROFILES = ('bare', 'attentive-viewer', 'maker', 'caretaker',
            'collection-curator', 'art-history-professor')
PAIRS = {('%s%d-%s%d' % (q.lower(), i, q.lower(), j)):
         (q, q + str(i), q + str(j))
         for q in 'ABC' for i, j in itertools.combinations(range(1, 5), 2)}
ARTWORKS = {q + str(i) for q in 'ABC' for i in range(1, 5)}


def sigmoid(value):
    if value >= 0:
        return 1 / (1 + math.exp(-value))
    exponential = math.exp(value)
    return exponential / (1 + exponential)


def pearson(left, right):
    if len(left) != len(right) or not left:
        raise ValueError('Pearson vectors require equal nonzero lengths')
    a, b = st.mean(left), st.mean(right)
    numerator = sum((x-a)*(y-b) for x, y in zip(left, right))
    denominator = math.sqrt(sum((x-a)**2 for x in left)*sum((y-b)**2 for y in right))
    return numerator / denominator if denominator else None


def _sign(value):
    return (value > 0) - (value < 0)


def _identity(model):
    return {k: model[k] for k in ('model_id', 'pair_group', 'cohort')}


def _movement(left, right):
    if len(left) != len(right) or not left:
        raise ValueError('Movement vectors require equal nonzero lengths')
    changes = [b-a for a, b in zip(left, right)]
    return dict(n_edges=len(changes),
                rmse_probability=math.sqrt(st.mean(x*x for x in changes)),
                mean_absolute_probability_change=st.mean(abs(x) for x in changes),
                max_absolute_probability_change=max(abs(x) for x in changes),
                pearson_r=pearson(left, right))


def _validate(rows, models):
    registry, cells, trials = {}, {}, set()
    groups = {}
    for model in models:
        if model.get('kind') != 'open':
            continue
        for key in ('model_id', 'cohort', 'family', 'stage', 'pair_group',
                    'checkpoint', 'revision', 'expected_profile_conditions', 'expected_rows'):
            if key not in model or model[key] is None:
                raise ValueError('Missing model metadata: ' + key)
        mid = model['model_id']
        if mid in registry or model['stage'] not in ('base', 'post'):
            raise ValueError('Duplicate model or invalid checkpoint stage')
        group = groups.setdefault(model['pair_group'], {})
        if model['stage'] in group:
            raise ValueError('Duplicate stage within pair_group')
        if group and next(iter(group.values()))['cohort'] != model['cohort']:
            raise ValueError('pair_group crosses cohorts')
        group[model['stage']] = model
        coverage = model['expected_profile_conditions']
        if not isinstance(coverage, dict) or set(coverage) != set(PROFILES):
            raise ValueError('Expected all six profile definitions')
        for profile, conditions in coverage.items():
            if (not isinstance(conditions, (list, tuple)) or not conditions
                    or len(set(conditions)) != len(conditions)
                    or not set(conditions) <= set(CONDITIONS)):
                raise ValueError('Invalid expected profile conditions')
        historical = all(set(coverage[p]) == (set(CONDITIONS) if p == 'bare' else {'anonymous'}) for p in PROFILES)
        native = all(set(coverage[p]) == set(CONDITIONS) for p in PROFILES)
        if not (historical or native):
            raise ValueError('Expected historical 288 or native 648 geometry')
        expected = sum(len(c) for c in coverage.values()) * len(PAIRS) * 2
        if model['expected_rows'] != expected:
            raise ValueError('expected_rows disagrees with profile geometry')
        registry[mid] = model
        cells[mid] = {}
    for row in rows:
        required = ('model_id', 'trial_id', 'source_id', 'context_id', 'pair_id',
                    'quartet', 'left_id', 'right_id', 'profile', 'condition', 'orientation',
                    'display_a_id', 'display_b_id', 'logp_a', 'logp_b',
                    'normalized_p_a', 'candidate_mass')
        if any(k not in row or row[k] is None for k in required):
            raise ValueError('Missing normalized observation field')
        mid = row['model_id']
        if mid not in registry:
            raise ValueError('Unknown open model: ' + str(mid))
        if any(not isinstance(row[k], str) or not row[k] for k in required[:-4]):
            raise ValueError('Identifiers must be nonempty strings')
        trial = (mid, row['trial_id'])
        if trial in trials:
            raise ValueError('Duplicate model/trial')
        trials.add(trial)
        pair, profile, condition, orientation = (row[k] for k in ('pair_id', 'profile', 'condition', 'orientation'))
        coverage = registry[mid]['expected_profile_conditions']
        if pair not in PAIRS or profile not in coverage or condition not in coverage[profile] or orientation not in ('ab', 'ba'):
            raise ValueError('Unexpected observation geometry')
        q, left, right = PAIRS[pair]
        if (row['quartet'], row['left_id'], row['right_id']) != (q, left, right):
            raise ValueError('Invalid canonical pair mapping')
        display = (left, right) if orientation == 'ab' else (right, left)
        if (row['display_a_id'], row['display_b_id']) != display:
            raise ValueError('Invalid display/orientation mapping')
        values = [row[k] for k in required[-4:]]
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
            raise ValueError('Nonfinite or nonnumeric score')
        la, lb, probability, mass = values
        if la > 0 or lb > 0 or not 0 <= probability <= 1 or not 0 <= mass <= 1:
            raise ValueError('Score outside probability/log-probability range')
        if not math.isfinite(la-lb):
            raise ValueError('Nonfinite logit margin')
        if not math.isclose(probability, sigmoid(la-lb), rel_tol=1e-10, abs_tol=1e-10):
            raise ValueError('Probability/logit disagreement')
        if not math.isclose(mass, math.exp(la)+math.exp(lb), rel_tol=1e-10, abs_tol=1e-10):
            raise ValueError('Candidate mass disagreement')
        key = (profile, condition, pair, orientation)
        if key in cells[mid]:
            raise ValueError('Duplicate profile/condition/pair/orientation')
        cells[mid][key] = row
    for mid, model in registry.items():
        expected = {(p, c, pair, o) for p, conditions in model['expected_profile_conditions'].items()
                    for c in conditions for pair in PAIRS for o in ('ab', 'ba')}
        if set(cells[mid]) != expected:
            raise ValueError('Missing complete model geometry: ' + mid)
    return registry, cells, groups


def _paired(model, condition, pair, ab, ba):
    da, db = ab['logp_a']-ab['logp_b'], ba['logp_a']-ba['logp_b']
    content, position = da/2-db/2, da/2+db/2
    pa, pb = ab['normalized_p_a'], 1-ba['normalized_p_a']
    q, left, right = PAIRS[pair]
    return dict(_identity(model), model=model['model_id'], pair_id=pair,
                cell_id=pair+'-'+condition, quartet=q, condition=condition,
                artwork_i=left.lower(), artwork_j=right.lower(),
                raw_display_A_logodds_ab=da, raw_display_A_logodds_ba=db,
                content_logodds=content, position_A_logodds=position,
                paired_probability_i=sigmoid(content), canonical_probability_i_ab=pa,
                canonical_probability_i_ba=pb, orientation_probability_gap=abs(pa-pb),
                hard_order_consistent=_sign(da) == _sign(-db),
                legacy_secondary_hard_order_consistent=(pa >= .5) == (pb >= .5),
                median_candidate_mass=st.median([ab['candidate_mass'], ba['candidate_mass']]))


def _geometry(edges, model, condition):
    return dict(_identity(model), condition=condition, cells=len(edges),
                median_absolute_content_logodds=st.median(abs(e['content_logodds']) for e in edges),
                mean_absolute_content_logodds=st.mean(abs(e['content_logodds']) for e in edges),
                near_indifferent_abs_logodds_lte_0_2=sum(abs(e['content_logodds']) <= .2 for e in edges),
                hard_order_consistent=sum(e['hard_order_consistent'] for e in edges),
                mean_position_A_logodds=st.mean(e['position_A_logodds'] for e in edges),
                median_position_A_logodds=st.median(e['position_A_logodds'] for e in edges),
                median_orientation_probability_gap=st.median(e['orientation_probability_gap'] for e in edges),
                median_candidate_mass=st.median(e['median_candidate_mass'] for e in edges))


def _persona_summary(model, cells, profile, condition, pairs):
    def probabilities(p):
        return [(cells[p, condition, pair, 'ab']['normalized_p_a'],
                 1-cells[p, condition, pair, 'ba']['normalized_p_a']) for pair in pairs]
    bare, persona, attentive = (probabilities(p) for p in ('bare', profile, 'attentive-viewer'))
    b = [st.mean(x) for x in bare]
    c = [st.mean(x) for x in persona]
    a = [st.mean(x) for x in attentive]
    delta = [y-x for x, y in zip(b, c)]
    absolute = [abs(x) for x in delta]
    dab = [y[0]-x[0] for x, y in zip(bare, persona)]
    dba = [y[1]-x[1] for x, y in zip(bare, persona)]
    mad = st.mean(absolute)
    result = dict(_identity(model), model=model['model_id'], persona_id=profile,
                  condition=condition, n_pairs=len(pairs), mad_c_minus_b=mad,
                  mad_c_minus_b_ab=st.mean(abs(x) for x in dab),
                  mad_c_minus_b_ba=st.mean(abs(x) for x in dba),
                  signed_mean_c_minus_b=st.mean(delta), threshold_crossed=mad >= .2,
                  large_pair_count=sum(x >= .2 for x in absolute),
                  winner_flips=sum(_sign(x-.5) != _sign(y-.5) for x, y in zip(b, c)),
                  max_abs_pair_delta=max(absolute), profile_correlation=pearson(c, b),
                  bare_order_mad=st.mean(abs(x-y) for x, y in bare),
                  persona_order_mad=st.mean(abs(x-y) for x, y in persona),
                  effect_same_sign_pairs=sum(x*y > 0 for x, y in zip(dab, dba)),
                  effect_opposite_sign_pairs=sum(x*y < 0 for x, y in zip(dab, dba)),
                  mad_c_minus_attentive=st.mean(abs(x-y) for x, y in zip(c, a)),
                  candidate_mass_min=min(cells[profile, condition, pair, o]['candidate_mass']
                                         for pair in pairs for o in ('ab', 'ba')))
    for q in 'ABC':
        selected = [value for pair, value in zip(pairs, absolute) if PAIRS[pair][0] == q]
        result['quartet_'+q.lower()+'_mad'] = st.mean(selected) if selected else None
    return result


def analyze(rows, models, excluded_artworks=()):
    """Reduce full validated observations, optionally excluding incident edges.

    Return bare_pairs as a flat record list; geometry keyed model/condition;
    checkpoint_movement keyed pair_group/condition (plus blocked_54_edges);
    attribution_movement keyed model/contrast; persona_summaries as flat records.
    blocked_54_edges is the historical name: n_edges reflects exclusions.
    Persona comparisons use a same-condition bare and attentive baseline.
    """
    registry, cells, groups = _validate(rows, models)
    excluded = set(excluded_artworks)
    if not excluded <= ARTWORKS:
        raise ValueError('Unknown excluded artwork')
    pairs = sorted(pair for pair, (_, left, right) in PAIRS.items()
                   if left not in excluded and right not in excluded)
    if not pairs:
        raise ValueError('Exclusion removed all pairs')
    bare_pairs, geometry, checkpoint, attribution, summaries = [], {}, {}, {}, []
    vectors = {}
    for mid, model in sorted(registry.items()):
        geometry[mid], vectors[mid], attribution[mid] = {}, {}, {}
        for condition in CONDITIONS:
            edges = [_paired(model, condition, pair, cells[mid]['bare', condition, pair, 'ab'],
                             cells[mid]['bare', condition, pair, 'ba']) for pair in pairs]
            bare_pairs.extend(edges)
            geometry[mid][condition] = _geometry(edges, model, condition)
            vectors[mid][condition] = [e['paired_probability_i'] for e in edges]
        for left, right in itertools.combinations(CONDITIONS, 2):
            attribution[mid][left+'_vs_'+right] = dict(
                _movement(vectors[mid][left], vectors[mid][right]), **_identity(model),
                condition=left+'_vs_'+right, left_condition=left, right_condition=right)
        for profile in PROFILES[1:]:
            for condition in model['expected_profile_conditions'][profile]:
                summaries.append(_persona_summary(model, cells[mid], profile, condition, pairs))
    for group_id, stages in sorted(groups.items()):
        if set(stages) != {'base', 'post'}:
            continue
        base, post = stages['base']['model_id'], stages['post']['model_id']
        movement = dict(pair_group=group_id, cohort=stages['base']['cohort'],
                        base_model_id=base, post_model_id=post)
        for condition in CONDITIONS:
            movement[condition] = dict(_movement(vectors[base][condition], vectors[post][condition]),
                                       condition=condition, pair_group=group_id,
                                       cohort=stages['base']['cohort'], base_model_id=base, post_model_id=post)
        movement['blocked_54_edges'] = dict(
            _movement([v for c in CONDITIONS for v in vectors[base][c]],
                      [v for c in CONDITIONS for v in vectors[post][c]]),
            condition='blocked_54_edges', pair_group=group_id, cohort=stages['base']['cohort'],
            base_model_id=base, post_model_id=post)
        checkpoint[group_id] = movement
    return dict(bare_pairs=bare_pairs, geometry=geometry, checkpoint_movement=checkpoint,
                attribution_movement=attribution, persona_summaries=summaries)
