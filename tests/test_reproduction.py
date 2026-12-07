"""Integration checks against retained scientific reference outputs, no archive."""
import json
import math
from pathlib import Path
import tempfile
import unittest
from analysis import api_models, open_weights, reproduce

ROOT = Path(__file__).resolve().parents[1]


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8'))


def lines(rel):
    return [json.loads(s) for s in (ROOT / rel).read_text(encoding='utf-8').splitlines()]


class ReproductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = load('data/models.json')
        cls.open_rows = lines('data/open_observations.jsonl')
        cls.api_rows = lines('data/api_observations.jsonl')
        cls.open = open_weights.analyze(cls.open_rows, cls.models)
        cls.api = api_models.analyze(cls.api_rows, cls.models)

    def close(self, actual, expected, path=''):
        if isinstance(expected, dict):
            for k, v in expected.items():
                self.assertIn(k, actual, path)
                self.close(actual[k], v, path + '/' + k)
        elif isinstance(expected, list):
            self.assertEqual(len(actual), len(expected), path)
            for i, v in enumerate(expected):
                self.close(actual[i], v, path + '/' + str(i))
        elif isinstance(expected, float):
            self.assertIsNotNone(actual, path)
            self.assertTrue(math.isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-10),
                            '%s: %r != %r' % (path, actual, expected))
        else:
            self.assertEqual(actual, expected, path)

    def test_historical_open_oracles(self):
        oracle = load('data/reference/historical_open.json')
        self.assertEqual(len(oracle['geometry']), 8)
        for mid, expected in oracle['geometry'].items():
            self.close(self.open['geometry'][mid], expected, mid)
        continuous = ('n_edges', 'rmse_probability', 'mean_absolute_probability_change',
                      'max_absolute_probability_change', 'pearson_r')
        for family, contrasts in oracle['checkpoint_movement'].items():
            group = next(m['pair_group'] for m in self.models if m['kind'] == 'open'
                         and m['family'] == family and m['cohort'] == 'historical-vllm')
            for contrast, expected in contrasts.items():
                self.close(self.open['checkpoint_movement'][group][contrast],
                           {k: expected[k] for k in continuous}, family + contrast)
        for mid, contrasts in oracle['attribution_movement'].items():
            for contrast, expected in contrasts.items():
                self.close(self.open['attribution_movement'][mid][contrast],
                           {k: expected[k] for k in continuous}, mid + contrast)
        index = {(r['model_id'], r['persona_id'], r['condition']): r
                 for r in self.open['persona_summaries']}
        self.assertEqual(len(oracle['persona_summaries']), 40)
        for expected in oracle['persona_summaries']:
            self.close(index[expected['model'], expected['persona_id'], 'anonymous'], expected)
        # Independent arithmetic primary profiles, including bare (not logit-paired).
        rows = {(r['model_id'], r['profile'], r['condition'], r['pair_id'], r['orientation']): r
                for r in self.open_rows}
        for mid, profiles in oracle['primary_probability_profiles'].items():
            for profile, pairs in profiles.items():
                for pair, probability in pairs.items():
                    ab = rows[mid, profile, 'anonymous', pair, 'ab']['normalized_p_a']
                    ba = rows[mid, profile, 'anonymous', pair, 'ba']['normalized_p_a']
                    self.close((ab + 1-ba)/2, probability, mid+profile+pair)

    def test_native_full_and_A3_excluded_oracles(self):
        oracle = load('data/reference/native_summary.json')
        native_models = [m for m in self.models if m['kind'] == 'open' and m['cohort'] == 'native-transformers']
        ids = {m['model_id'] for m in native_models}
        rows = [r for r in self.open_rows if r['model_id'] in ids]
        for label, exclusion in [('full', ()), ('A3_excluded', ('A3',))]:
            reduced = open_weights.analyze(rows, native_models, exclusion)
            index = {(r['model_id'], r['persona_id'], r['condition']): r for r in reduced['persona_summaries']}
            lookup = {(r['model_id'], r['profile'], r['condition'], r['pair_id'], r['orientation']): r for r in rows}
            for mid, model in oracle['panels'][label]['models'].items():
                pairs = model['pairs']
                self.assertEqual(len(pairs), 18 if label == 'full' else 15)
                for condition, profiles in model['conditions'].items():
                    for profile, expected in profiles.items():
                        ps, gaps = [], []
                        for pair in pairs:
                            ab = lookup[mid, profile, condition, pair, 'ab']['normalized_p_a']
                            ba = 1-lookup[mid, profile, condition, pair, 'ba']['normalized_p_a']
                            ps.append((ab+ba)/2); gaps.append(abs(ab-ba))
                        self.close(ps, expected['preference_by_pair'], mid+profile+condition)
                        self.close(sum(gaps)/len(gaps)*100, expected['mean_absolute_order_gap_pp'])
                        if profile != 'bare':
                            got = index[mid, profile, condition]
                            self.close(got['mad_c_minus_b']*100, expected['mean_absolute_shift_from_bare_pp'])
                            self.close(got['max_abs_pair_delta']*100, expected['maximum_absolute_shift_from_bare_pp'])
                            self.close(got['n_pairs'], expected['matched_pairs'])
            self.assertEqual(len(reduced['checkpoint_movement']), 2)

    def test_all_eight_API_oracles(self):
        oracle = load('data/reference/api.json')
        ids = set(oracle['API_systems'])
        self.assertEqual(ids, {r['system_id'] for r in self.api['cells']})
        expected = [r for r in oracle['persona_summaries'] if r['system_id'] in ids]
        index = {(r['system_id'], r['persona_id'], r['condition']): r for r in self.api['persona_summaries']}
        self.assertEqual(len(expected), 120)
        for row in expected:
            self.close(index[row['system_id'], row['persona_id'], row['condition']], row)
        for name, keys in [('orientation_diagnostics', ('system_id', 'profile', 'condition')),
                           ('artwork_win_counts', ('system_id', 'profile', 'condition', 'artwork'))]:
            index = {tuple(r[k] for k in keys): r for r in self.api[name]}
            expected = [r for r in oracle[name] if r['system_id'] in ids]
            self.assertEqual(len(index), len(expected))
            for row in expected:
                self.close(index[tuple(row[k] for k in keys)], row)
        sim = {(r['system_a'], r['system_b'], r['condition']): r for r in self.api['bare_similarities']}
        for row in oracle['Large_to_API_bare']:
            a, b = sorted(('mistral-large-4-0', row['other_system']))
            self.close(sim[a, b, 'anonymous'], row['anonymous'])
            self.close(sim[a, b, 'blocked54'], row['all_54_edges'])

    def test_exact_export_geometry_and_context_bindings(self):
        self.assertEqual(len(self.models), 20)
        self.assertEqual(len(self.open_rows), 4896)
        self.assertEqual(len(self.api_rows), 25920)
        contexts = {r['context_id']: r for r in lines('data/contexts.jsonl')}
        sources = {r['source_id'] for r in load('sources/register.json')['sources']}
        for row in self.open_rows + self.api_rows:
            self.assertIn(row['source_id'], sources)
            context = contexts[row['context_id']]
            for k in ('profile', 'pair_id', 'quartet', 'left_id', 'right_id', 'condition',
                      'orientation', 'display_a_id', 'display_b_id'):
                self.assertEqual(row[k], context[k])
            self.assertTrue(context['prompt'])
            candidates = ('A', 'B') if 'choice' in row else (' A', ' B')
            self.assertEqual((context['candidate_a'], context['candidate_b']), candidates)
        self.assertEqual(len(lines('data/intervention_contexts.jsonl')), 708)
        c4 = [r for r in self.api['artwork_win_counts'] if
              r['artwork'] == 'C4' and r['profile'] == 'bare' and r['condition'] == 'anonymous']
        self.assertEqual(len(c4), 8)
        self.assertTrue(all(r['wins'] == 0 and r['trials'] == 30 for r in c4))

    def test_generated_reproduction_outputs(self):
        with tempfile.TemporaryDirectory() as output:
            result = reproduce.run(ROOT, Path(output))
            self.assertEqual(result['audit']['status'], 'PASS')
            self.assertEqual(result['audit']['reference_checks']['api_persona_rows'], 120)
            self.assertEqual(result['audit']['open_matched_pairs'], 6)
            self.assertEqual(result['audit']['intervention_verification']['status'], 'PASS')
            self.assertEqual(result['interventions']['groups']['p94']['verdict'], 'TASTE_SPECIFIC')
            self.assertEqual(len(result['api'].get('sampling_noise_reference', {}).get('contrasts', [])), 232)
            expected = ('results.json', 'verification.json', 'readout.txt',
                        'intervention_verification.json', 'interventions_readout.txt',
                        'tables/intervention_fit.csv', 'tables/intervention_property_profiles.csv',
                        'tables/intervention_held_out.csv', 'tables/intervention_quartets.csv',
                        'tables/transport_settings.csv', 'tables/intervention_training_curves.csv',
                        'tables/curator_calibration_settings.csv',
                        'tables/open_geometry.csv', 'tables/open_checkpoint_movement.csv',
                        'tables/open_persona.csv', 'tables/api_persona.csv',
                        'tables/api_bare_similarity.csv', 'tables/api_attribution.csv',
                        'tables/api_noise_benchmark.csv',
                        'tables/native_A3_excluded_persona.csv', 'tables/intervention_outcomes.csv')
            for name in expected:
                self.assertTrue((Path(output)/name).is_file(), name)
            saved = json.loads((Path(output)/'results.json').read_text())
            self.assertEqual(len(saved['api']['bare_similarities']), 112)


if __name__ == '__main__':
    unittest.main()
