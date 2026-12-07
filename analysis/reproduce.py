"""Recompute the completed panels on CPU; never import a collection harness.

Usage: python3 -m analysis.reproduce [--output outputs]
Only exported JSON/JSONL is read. No archive, network, credentials or packages.
"""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import statistics as st
from . import api_models, api_noise, open_weights


TOLERANCE = 1e-10
CONTINUOUS = ('n_edges', 'rmse_probability', 'mean_absolute_probability_change',
              'max_absolute_probability_change', 'pearson_r')


def load(root, rel):
    return json.loads((root / rel).read_text(encoding='utf-8'))


def load_lines(root, rel):
    return [json.loads(s) for s in (root / rel).read_text(encoding='utf-8').splitlines()]


def compare(actual, expected, path='reference'):
    """Check every selected oracle field; computed output may add identity labels."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            raise ValueError(path + ': expected a mapping')
        for key, value in expected.items():
            if key not in actual:
                raise ValueError(path + ': missing ' + key)
            compare(actual[key], value, path + '/' + key)
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise ValueError(path + ': list length mismatch')
        for i, value in enumerate(expected):
            compare(actual[i], value, path + '/' + str(i))
    elif isinstance(expected, float):
        if (not isinstance(actual, (float, int)) or not math.isfinite(actual)
                or not math.isclose(actual, expected, rel_tol=TOLERANCE, abs_tol=TOLERANCE)):
            raise ValueError('%s: %r != %r' % (path, actual, expected))
    elif actual != expected:
        raise ValueError('%s: %r != %r' % (path, actual, expected))


def api_attribution(cells):
    index = {(r['system_id'], r['profile'], r['condition'], r['pair_id']): r['p_left'] for r in cells}
    result = []
    for system in sorted({r['system_id'] for r in cells}):
        for zero, one in [('anonymous', 'correct'), ('anonymous', 'permuted'), ('permuted', 'correct')]:
            xs, ys = ([index[system, 'bare', c, p] for p in api_models.EXPECTED_PAIRS] for c in (zero, one))
            delta = [y-x for x, y in zip(xs, ys)]
            result.append(dict(system_id=system, profile_id='bare', condition_zero=zero, condition_one=one,
                contrast_id=one+'-minus-'+zero, mad_condition_movement=st.fmean(abs(d) for d in delta),
                signed_mean_condition_movement=st.fmean(delta), max_abs_pair_movement=max(abs(d) for d in delta),
                winner_flips=sum(api_models.winner(x) != api_models.winner(y) for x, y in zip(xs, ys))))
    return result


def verify_references(root, models, rows, opened, api, excluded):
    historical = load(root, 'data/reference/historical_open.json')
    for mid, expected in historical['geometry'].items():
        compare(opened['geometry'][mid], expected, 'historical geometry/'+mid)
    for family, contrasts in historical['checkpoint_movement'].items():
        group = next(m['pair_group'] for m in models if m['kind'] == 'open'
                     and m['family'] == family and m['cohort'] == 'historical-vllm')
        for contrast, expected in contrasts.items():
            compare(opened['checkpoint_movement'][group][contrast], {k: expected[k] for k in CONTINUOUS},
                    'checkpoint/'+family+'/'+contrast)
    for mid, contrasts in historical['attribution_movement'].items():
        for contrast, expected in contrasts.items():
            compare(opened['attribution_movement'][mid][contrast], {k: expected[k] for k in CONTINUOUS},
                    'attribution/'+mid+'/'+contrast)
    summaries = {(r['model_id'], r['persona_id'], r['condition']): r for r in opened['persona_summaries']}
    for row in historical['persona_summaries']:
        compare(summaries[row['model'], row['persona_id'], 'anonymous'], row, 'historical persona')
    raw = {(r['model_id'], r['profile'], r['condition'], r['pair_id'], r['orientation']): r for r in rows}
    primary_count = 0
    for mid, profiles in historical['primary_probability_profiles'].items():
        for profile, pairs in profiles.items():
            for pair, probability in pairs.items():
                ab = raw[mid, profile, 'anonymous', pair, 'ab']['normalized_p_a']
                ba = raw[mid, profile, 'anonymous', pair, 'ba']['normalized_p_a']
                compare((ab+1-ba)/2, probability, 'historical primary profile')
                primary_count += 1
    native = load(root, 'data/reference/native_summary.json')
    native_cells = 0
    for label, reduced in [('full', opened), ('A3_excluded', excluded)]:
        index = {(r['model_id'], r['persona_id'], r['condition']): r for r in reduced['persona_summaries']}
        for mid, model in native['panels'][label]['models'].items():
            for condition, profiles in model['conditions'].items():
                for profile, expected in profiles.items():
                    probabilities, gaps = [], []
                    for pair in model['pairs']:
                        ab = raw[mid, profile, condition, pair, 'ab']['normalized_p_a']
                        ba = 1-raw[mid, profile, condition, pair, 'ba']['normalized_p_a']
                        probabilities.append((ab+ba)/2); gaps.append(abs(ab-ba))
                    compare(probabilities, expected['preference_by_pair'], 'native primary/'+label)
                    compare(st.fmean(gaps)*100, expected['mean_absolute_order_gap_pp'], 'native order')
                    if profile != 'bare':
                        got = index[mid, profile, condition]
                        compare(got['mad_c_minus_b']*100, expected['mean_absolute_shift_from_bare_pp'], 'native MAD')
                        compare(got['max_abs_pair_delta']*100, expected['maximum_absolute_shift_from_bare_pp'], 'native maximum')
                        compare(got['n_pairs'], expected['matched_pairs'], 'native denominator')
                    native_cells += 1
    oracle = load(root, 'data/reference/api.json')
    api_ids = set(oracle['API_systems'])
    compare(sorted({r['system_id'] for r in api['cells']}), sorted(api_ids), 'API model roster')
    indexes = {
        'persona_summaries': ('system_id', 'persona_id', 'condition'),
        'orientation_diagnostics': ('system_id', 'profile', 'condition'),
        'artwork_win_counts': ('system_id', 'profile', 'condition', 'artwork'),
    }
    counts = {}
    for name, keys in indexes.items():
        actual = {tuple(r[k] for k in keys): r for r in api[name]}
        selected = [r for r in oracle[name] if r['system_id'] in api_ids]
        if len(selected) != len(actual):
            raise ValueError('API oracle coverage: '+name)
        for row in selected:
            compare(actual[tuple(row[k] for k in keys)], row, 'API '+name)
        counts[name] = len(selected)
    sim = {(r['system_a'], r['system_b'], r['condition']): r for r in api['bare_similarities']}
    for row in oracle['Large_to_API_bare']:
        a, b = sorted(('mistral-large-4-0', row['other_system']))
        compare(sim[a, b, 'anonymous'], row['anonymous'], 'API similarity/anonymous')
        compare(sim[a, b, 'blocked54'], row['all_54_edges'], 'API similarity/blocked54')
    attr = {(r['system_id'], r['contrast_id']): r for r in api['attribution_movement']}
    for system, contrasts in oracle['API_bare_attribution'].items():
        for row in contrasts:
            compare(attr[system, row['contrast_id']], row, 'API attribution')
    return dict(historical_open_models=len(historical['geometry']), historical_persona_rows=len(historical['persona_summaries']),
        historical_primary_probabilities=primary_count, native_profile_condition_cells_full_and_excluded=native_cells,
        api_persona_rows=counts['persona_summaries'], api_orientation_rows=counts['orientation_diagnostics'],
        api_artwork_rows=counts['artwork_win_counts'], api_bare_attribution_rows=len(attr),
        retained_API_similarity_oracles=14, tolerance=TOLERANCE,
        excluded_historical_fields='bootstrap intervals and historical non-primary direction counts are retained, not recomputed')


def csv_write(path, rows):
    if not rows:
        raise ValueError('Refusing to emit an empty table: '+str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def run(root, output) -> dict:
    from . import interventions, intervention_tables
    root, output = Path(root).resolve(), Path(output).resolve()
    # Generated artifacts may be replaced; scientific data and source authorities may not.
    if any(output == root/d or root/d in output.parents for d in ('data', 'sources', 'analysis', 'tests', 'tools')) or output == root:
        raise ValueError('Output must not overwrite code or input directories')
    models = load(root, 'data/models.json')
    open_rows, api_rows = (load_lines(root, 'data/'+kind+'_observations.jsonl') for kind in ('open', 'api'))
    opened: dict = open_weights.analyze(open_rows, models)
    api: dict = api_models.analyze(api_rows, models)
    native_models = [m for m in models if m['kind'] == 'open' and m['cohort'] == 'native-transformers']
    native_ids = {m['model_id'] for m in native_models}
    excluded: dict = open_weights.analyze([r for r in open_rows if r['model_id'] in native_ids], native_models, ('A3',))
    api['attribution_movement'] = api_attribution(api['cells'])
    api['sampling_noise_reference'] = api_noise.analyze(api_rows, models)
    checks = verify_references(root, models, open_rows, opened, api, excluded)
    intervention_results = interventions.analyze(root)
    sources = load(root, 'sources/register.json')
    source_ids = {s['source_id'] for s in sources['sources']}
    contexts = {c['context_id']: c for c in load_lines(root, 'data/contexts.jsonl')}
    for row in open_rows + api_rows:
        if row['source_id'] not in source_ids or row['context_id'] not in contexts:
            raise ValueError('Unresolved source or prompt context')
        c = contexts[row['context_id']]
        for key in ('profile', 'pair_id', 'condition', 'orientation', 'left_id', 'right_id', 'display_a_id', 'display_b_id'):
            if c[key] != row[key]:
                raise ValueError('Row/context mismatch: '+key)
    audit = dict(status='PASS', open_observations=len(open_rows), api_accepted_choices=len(api_rows),
        open_models=len(opened['geometry']), api_models=len({r['system_id'] for r in api['cells']}),
        open_matched_pairs=len(opened['checkpoint_movement']), api_unordered_comparisons=len(api['bare_similarities'])//4,
        contexts=len(contexts), source_files_checked_unchanged_at_export=sources['source_files_checked_unchanged'],
        reference_checks=checks, new_reductions=['native base/post paired geometry', 'all 28 API bare model-pair comparisons',
                                               'exact pair/order-stratified API noise references'],
        api_noise_contrasts=len(api['sampling_noise_reference']['contrasts']),
        intervention_status='Headline intervention/transport outcomes recomputed from saved scores; auxiliary vector/map diagnostics retained only',
        intervention_verification=intervention_results['verification'],
        execution='Python standard library; CPU; no network, credentials, inference or archive access')
    results = dict(open=opened, native_A3_excluded=excluded, api=api, interventions=intervention_results, audit=audit)
    output.mkdir(parents=True, exist_ok=True)
    for name, payload in [('results.json', results), ('verification.json', audit),
                          ('intervention_verification.json', intervention_results['verification'])]:
        (output/name).write_text(json.dumps(payload, sort_keys=True, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    tables = {
        'open_geometry': [r for v in opened['geometry'].values() for r in v.values()],
        'open_bare_pairs': opened['bare_pairs'],
        'open_checkpoint_movement': [v[c] for v in opened['checkpoint_movement'].values() for c in (*open_weights.CONDITIONS, 'blocked_54_edges')],
        'open_attribution': [r for v in opened['attribution_movement'].values() for r in v.values()],
        'open_persona': opened['persona_summaries'],
        'api_cells': api['cells'], 'api_persona': api['persona_summaries'],
        'api_orientation': api['orientation_diagnostics'], 'api_artwork_wins': api['artwork_win_counts'],
        'api_bare_similarity': api['bare_similarities'], 'api_attribution': api['attribution_movement'],
        'api_noise_benchmark': api['sampling_noise_reference']['contrasts'],
        'native_A3_excluded_persona': excluded['persona_summaries'],
        'native_A3_excluded_checkpoint_movement': [v[c] for v in excluded['checkpoint_movement'].values() for c in (*open_weights.CONDITIONS, 'blocked_54_edges')],
        'intervention_outcomes': intervention_tables.numeric_index(intervention_results),
    }
    tables.update(intervention_tables.tables(intervention_results, load(root,'data/intervention_reproduction/inputs.json')))
    for name, rows in tables.items():
        csv_write(output/'tables'/(name+'.csv'), rows)
    lines = ['WHERE DOES TASTE LIVE? — analytical foundation', '',
        'VERIFIED: %d open score rows / %d accepted API choices.' % (len(open_rows), len(api_rows)),
        '%d matched open-weight base/post pairs; %d deployed API respondents.' % (audit['open_matched_pairs'], audit['api_models']),
        'Historical vLLM and native Transformers remain separate; this is text-mediated choice, not visual perception.', '',
        'BASE -> POST: paired-logit probability RMSE, blocked 54 cells (not a size or family causal estimate):']
    for group, values in opened['checkpoint_movement'].items():
        lines.append('  %s: %.6f' % (group, values['blocked_54_edges']['rmse_probability']))
    lines += ['', 'NATIVE MAKER, ANONYMOUS: arithmetic primary MAD / order gap (percentage points):']
    for row in opened['persona_summaries']:
        if row['cohort'] == 'native-transformers' and row['persona_id'] == 'maker' and row['condition'] == 'anonymous':
            lines.append('  %s: %.3f / %.3f pp' % (row['model_id'], row['mad_c_minus_b']*100, row['persona_order_mad']*100))
    c4 = [r for r in api['artwork_win_counts'] if r['artwork'] == 'C4' and r['profile'] == 'bare' and r['condition'] == 'anonymous']
    lines += ['', 'BARE ANONYMOUS C4: '+', '.join('%s %d/%d' % (r['system_id'], r['wins'], r['trials']) for r in c4), '',
        'API comparison table covers all 28 unordered model pairs, each by condition and blocked54.',
        'The .20 persona MAD line is the original practical reference, not statistical significance.', '',
        'INTERVENTIONS: headline target/property/generalisation/transport outcomes recomputed from saved scores; no model execution.']
    p94 = intervention_results['groups']['p94']
    lines.append('Packet 94 common seven-quartet mean probability / favourite-first count:')
    for arm in ('clean', 'own5', 'a4c4', 'a1c3'):
        r = p94['held_out'][arm]
        lines.append('  %s: %.1f%% / %d/7' % (arm, r['mean_p_pct'], r['favourite_first']))
    lines += ['', 'API MAKER, ANONYMOUS: observed MAD / expected no-group-difference MAD / 95th reference percentile (pp):']
    for row in api['sampling_noise_reference']['contrasts']:
        if (row['contrast_kind'] == 'persona_vs_bare' and row['comparison_profile'] == 'maker'
                and row['comparison_condition'] == 'anonymous'):
            lines.append('  %s: %.3f / %.3f / %.3f pp' % (row['system_id'], 100*row['observed_mad'],
                100*row['reference_mean_mad'], 100*row['reference_p95_mad']))
    lines += ['Conditional relabeling reference assumes exchangeable accepted responses and independent strata, including cross-phase stability.',
        'The reference is fixed-bank sampling calibration; the original .20 practical movement reference remains unchanged.', '',
        'Packet 94 recorded verdict: '+p94['verdict'],
        'A4/C4 was not an original human-taste training target: A4 was the researcher\'s pick; C4 was selected from the model\'s low ranking.',
        'Synthetic property probes were hypothesis-informed; the same seven quartets were used across successive intervention evaluations.', '',
        'Report, figure navigation and publication details: README.md. Code/text/data licenses and third-party image terms: NOTICE.md. Reproduction collects no new responses and trains no model.']
    (output/'readout.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    (output/'interventions_readout.txt').write_text(intervention_tables.readout(intervention_results), encoding='utf-8')
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('outputs'))
    args = parser.parse_args()
    result = run(Path(__file__).resolve().parents[1], args.output)
    print(json.dumps(result['audit'], indent=2, sort_keys=True))
