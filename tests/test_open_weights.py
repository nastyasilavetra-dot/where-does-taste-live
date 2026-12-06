"""Synthetic complete geometry; no archived results or third-party packages."""
import copy
import itertools
import math
import unittest

from analysis.open_weights import analyze

CONDITIONS = ('anonymous', 'correct', 'permuted')
PROFILES = ('bare', 'attentive-viewer', 'maker', 'caretaker',
            'collection-curator', 'art-history-professor')


def fixture(native=False, groups=1):
    rows, models = [], []
    for group in range(groups):
        for stage in ('base', 'post'):
            mid = '%s-%s' % (group, stage)
            coverage = {p: list(CONDITIONS if native or p == 'bare' else ('anonymous',))
                        for p in PROFILES}
            models.append(dict(model_id=mid, kind='open', cohort='cohort-%s' % group,
                               family='synthetic', stage=stage, pair_group='group-%s' % group,
                               checkpoint=mid, revision='test',
                               expected_rows=648 if native else 288,
                               expected_profile_conditions=coverage))
            for profile, conditions in coverage.items():
                for condition in conditions:
                    for q in 'ABC':
                        for i, j in itertools.combinations(range(1, 5), 2):
                            left, right = q + str(i), q + str(j)
                            content = (j - i) * .3 + (stage == 'post') * .2 + CONDITIONS.index(condition) * .15
                            position = 1.4
                            if profile != 'bare':
                                content += PROFILES.index(profile) * .2
                            for orientation in ('ab', 'ba'):
                                margin = position + (content if orientation == 'ab' else -content)
                                la, lb = -3 + min(margin, 0), -3 - max(margin, 0)
                                rows.append(dict(model_id=mid, trial_id='%s-%s-%s-%s-%s' % (profile, condition, left, right, orientation),
                                                 source_id='synthetic', context_id='synthetic', pair_id=(left+'-'+right).lower(),
                                                 quartet=q, left_id=left, right_id=right, profile=profile, condition=condition,
                                                 orientation=orientation, display_a_id=left if orientation == 'ab' else right,
                                                 display_b_id=right if orientation == 'ab' else left,
                                                 logp_a=la, logp_b=lb, normalized_p_a=1/(1+math.exp(-margin)),
                                                 candidate_mass=math.exp(la)+math.exp(lb)))
    return rows, models


class OpenWeightsTests(unittest.TestCase):
    def test_geometry_and_movement(self):
        rows, models = fixture(groups=2)
        result = analyze(rows, models)
        self.assertEqual(set(result), {'bare_pairs', 'geometry', 'checkpoint_movement',
                                      'attribution_movement', 'persona_summaries'})
        self.assertEqual(len(result['bare_pairs']), 216)
        edge = result['bare_pairs'][0]
        self.assertAlmostEqual(edge['content_logodds'], .3)
        self.assertAlmostEqual(edge['position_A_logodds'], 1.4)
        self.assertAlmostEqual(edge['paired_probability_i'], 1/(1+math.exp(-.3)))
        self.assertFalse(edge['hard_order_consistent'])
        geo = result['geometry']['0-base']['anonymous']
        self.assertEqual(geo['cells'], 18)
        self.assertAlmostEqual(geo['mean_absolute_content_logodds'], .5)
        movement = result['checkpoint_movement']['group-0']
        self.assertEqual(movement['blocked_54_edges']['n_edges'], 54)
        self.assertEqual(movement['anonymous']['n_edges'], 18)
        self.assertEqual(movement['base_model_id'], '0-base')
        changes = [1/(1+math.exp(-((j-i)*.3+.2))) - 1/(1+math.exp(-(j-i)*.3))
                   for q in 'ABC' for i, j in itertools.combinations(range(1, 5), 2)]
        self.assertAlmostEqual(movement['anonymous']['rmse_probability'],
                               math.sqrt(sum(x*x for x in changes)/18))
        self.assertAlmostEqual(movement['anonymous']['mean_absolute_probability_change'],
                               sum(abs(x) for x in changes)/18)
        self.assertNotIn('rmse_bootstrap_95pct_edge_interval', movement['anonymous'])
        self.assertEqual(result['attribution_movement']['0-base']['anonymous_vs_correct']['n_edges'], 18)

    def test_six_matched_transitions_and_cohort_guard(self):
        rows, models = fixture(groups=6)
        result = analyze(rows, models)
        self.assertEqual(len(result['checkpoint_movement']), 6)
        self.assertEqual(len(result['persona_summaries']), 60)
        models[1]['cohort'] = 'another-cohort'
        with self.assertRaises(ValueError):
            analyze(rows, models)

    def test_primary_persona_is_arithmetic_not_logit(self):
        rows, models = fixture(native=True)
        result = analyze(rows, models)
        self.assertEqual(len(result['persona_summaries']), 30)
        summary = next(x for x in result['persona_summaries'] if x['model_id'] == '0-base'
                       and x['persona_id'] == 'maker' and x['condition'] == 'correct')
        def probabilities(profile):
            cells = {}
            for r in rows:
                if r['model_id'] == '0-base' and r['profile'] == profile and r['condition'] == 'correct':
                    cells.setdefault(r['pair_id'], []).append(r['normalized_p_a'] if r['orientation'] == 'ab' else 1-r['normalized_p_a'])
            return {k: sum(v)/2 for k, v in cells.items()}
        bare, persona = probabilities('bare'), probabilities('maker')
        expected = sum(abs(persona[k]-bare[k]) for k in bare)/18
        self.assertAlmostEqual(summary['mad_c_minus_b'], expected)
        self.assertEqual(summary['cohort'], 'cohort-0')
        self.assertEqual(summary['pair_group'], 'group-0')
        self.assertEqual(summary['n_pairs'], 18)

    def test_exclusion_validates_full_input_then_reduces(self):
        rows, models = fixture(native=True)
        result = analyze(rows, models, excluded_artworks=('A3',))
        self.assertEqual(result['geometry']['0-base']['anonymous']['cells'], 15)
        self.assertEqual(result['checkpoint_movement']['group-0']['blocked_54_edges']['n_edges'], 45)
        self.assertTrue(all('a3' not in r['pair_id'] for r in result['bare_pairs']))
        damaged = [r for r in rows if r['left_id'] != 'A3' and r['right_id'] != 'A3']
        with self.assertRaises(ValueError):
            analyze(damaged, models, excluded_artworks=('A3',))

    def test_validation(self):
        rows, models = fixture()
        mutations = [lambda rs: rs.pop(), lambda rs: rs.append(dict(rs[0], trial_id='different')),
                     lambda rs: rs[0].update(normalized_p_a=float('nan')),
                     lambda rs: rs[0].update(normalized_p_a=.123),
                     lambda rs: rs[0].update(candidate_mass=.9),
                     lambda rs: rs[0].update(logp_a=float('inf')),
                     lambda rs: rs[0].update(display_a_id=rs[0]['right_id']),
                     lambda rs: rs[0].update(pair_id='a2-a1'),
                     lambda rs: rs[1].update(trial_id=rs[0]['trial_id'])]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                damaged = copy.deepcopy(rows)
                mutation(damaged)
                with self.assertRaises(ValueError):
                    analyze(damaged, models)

    def test_threeway_tie_consistency(self):
        rows, models = fixture()
        for r in rows:
            if r['profile'] == 'bare':
                la, lb = (-3., -3.) if r['orientation'] == 'ab' else (-4., -3.)
                r.update(logp_a=la, logp_b=lb, normalized_p_a=1/(1+math.exp(lb-la)),
                         candidate_mass=math.exp(la)+math.exp(lb))
        result = analyze(rows, models)
        self.assertTrue(all(not r['hard_order_consistent'] for r in result['bare_pairs']))


if __name__ == '__main__':
    unittest.main()
