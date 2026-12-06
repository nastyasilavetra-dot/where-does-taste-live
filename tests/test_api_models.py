import copy
import itertools
import unittest
from analysis.api_models import analyze

PROFILES = ('bare', 'attentive-viewer', 'maker', 'caretaker',
            'collection-curator', 'art-history-professor')
CONDITIONS = ('anonymous', 'correct', 'permuted')
PAIRS = tuple('%s%d-%s%d' % (q, a, q, b) for q in 'abc'
              for a, b in itertools.combinations(range(1, 5), 2))


def fixture():
    models = [dict(model_id=m, kind='api', cohort='mock', family=m,
                   stage='post', expected_rows=3240) for m in ('mock-1', 'mock-2')]
    rows = []
    for mi, model in enumerate(models):
        for pi, profile in enumerate(PROFILES):
            for condition, pair, orientation, trial in itertools.product(
                    CONDITIONS, PAIRS, ('ab', 'ba'), range(5)):
                left, right = pair.upper().split('-')
                da, db = (left, right) if orientation == 'ab' else (right, left)
                # Display-A preference in bare; maker instead always picks left.
                choice = ('A' if orientation == 'ab' else 'B') if pi >= 2 else 'A'
                if mi == 1:
                    choice = 'B' if choice == 'A' else 'A'
                rows.append(dict(model_id=model['model_id'], trial_id='opaque-%d' % len(rows),
                                 source_id='mock', context_id='mock', pair_id=pair,
                                 quartet=pair[0].upper(), left_id=left, right_id=right,
                                 profile=profile, condition=condition, orientation=orientation,
                                 display_a_id=da, display_b_id=db, choice=choice))
    return rows, models


class ApiModelsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.models = fixture()

    def test_balanced_outputs_and_estimands(self):
        result = analyze(iter(self.rows), self.models)
        self.assertIn('cells', result)
        self.assertEqual(set(result), {'cells', 'persona_summaries', 'orientation_diagnostics',
                                      'bare_similarities', 'artwork_win_counts'})
        self.assertEqual(len(result['cells']), 648)
        self.assertEqual(len(result['persona_summaries']), 30)
        self.assertEqual(len(result['orientation_diagnostics']), 36)
        self.assertEqual(len(result['bare_similarities']), 4)
        self.assertEqual(len(result['artwork_win_counts']), 432)
        cell = result['cells'][0]
        self.assertEqual((cell['p_left_ab'], cell['p_left_ba'], cell['p_left']), (1, 0, .5))
        self.assertEqual((cell['n_ab'], cell['n_ba'], cell['left_wins_ab'], cell['left_wins_ba']),
                         (5, 5, 5, 0))
        summary = next(s for s in result['persona_summaries']
                       if s['system_id'] == 'mock-1' and s['persona_id'] == 'maker'
                       and s['condition'] == 'anonymous')
        for key in ('mad_c_minus_b', 'signed_mean_c_minus_b', 'mad_c_minus_attentive',
                    'signed_mean_c_minus_attentive', 'quartet_a_mad', 'quartet_b_mad',
                    'quartet_c_mad', 'signed_display_a_rate_change'):
            self.assertAlmostEqual(summary[key], -.5 if key == 'signed_display_a_rate_change' else .5)
        self.assertEqual(summary['winner_flips'], 18)
        self.assertTrue(summary['threshold_crossed'])
        self.assertEqual(summary['profile_correlation'], None)
        self.assertEqual(summary['ab_only_mad_c_minus_b'], 0)
        self.assertEqual(summary['ba_only_mad_c_minus_b'], 1)
        self.assertEqual(summary['mad_orientation_gap_interaction'], 1)
        self.assertEqual(summary['effect_orientation_zero_product_pairs'], 18)
        diagnostic = result['orientation_diagnostics'][0]
        self.assertEqual(diagnostic['pure_position_pairs'], 18)
        self.assertEqual(diagnostic['display_A_rate'], 1)
        self.assertEqual(diagnostic['same_strict_artwork_majority_both_orders'], 0)
        sim = result['bare_similarities'][-1]
        self.assertEqual(sim['n_pairs'], 54)
        self.assertEqual(sim['mad'], 0)
        self.assertEqual(sim['rmse'], 0)
        self.assertEqual(sim['same_ternary_winner'], 54)
        self.assertIsNone(sim['pearson_r'])
        self.assertTrue(all(x['trials'] == 30 for x in result['artwork_win_counts']))
        self.assertEqual(sum(x['wins'] for x in result['artwork_win_counts']), len(self.rows))

    def test_nonconstant_similarity_and_actual_choices(self):
        rows = copy.deepcopy(self.rows)
        for r in rows:
            if r['profile'] == 'bare':
                chosen = r['left_id'] if r['pair_id'] in PAIRS[:9] else r['right_id']
                if r['model_id'] == 'mock-2':
                    chosen = r['right_id'] if chosen == r['left_id'] else r['left_id']
                r['choice'] = 'A' if r['display_a_id'] == chosen else 'B'
        result = analyze(rows, self.models)
        for s in result['bare_similarities']:
            self.assertAlmostEqual(s['mad'], 1)
            self.assertAlmostEqual(s['rmse'], 1)
            self.assertAlmostEqual(s['pearson_r'], -1)
            self.assertEqual(s['strict_opposite_majorities'], s['n_pairs'])

    def test_fractional_votes_preserve_secondary_and_order_estimands(self):
        rows = copy.deepcopy(self.rows)
        for i, row in enumerate(rows):
            profile, order = row['profile'], row['orientation']
            count = (4 if order == 'ab' else 1) if profile == 'bare' else (
                2 if profile == 'attentive-viewer' else (1 if order == 'ab' else 4))
            chosen = row['left_id'] if i % 5 < count else row['right_id']
            row['choice'] = 'A' if chosen == row['display_a_id'] else 'B'
        result = analyze(rows, self.models)
        s = next(x for x in result['persona_summaries']
                 if x['system_id'] == 'mock-1' and x['persona_id'] == 'maker'
                 and x['condition'] == 'anonymous')
        self.assertAlmostEqual(s['mad_c_minus_b'], 0)
        self.assertAlmostEqual(s['mad_c_minus_attentive'], .1)
        self.assertAlmostEqual(s['mad_a_minus_b_attentive'], .1)
        self.assertAlmostEqual(s['signed_mean_a_minus_b_attentive'], -.1)
        self.assertAlmostEqual(s['ab_only_mad_c_minus_b'], .6)
        self.assertAlmostEqual(s['ba_only_mad_c_minus_b'], .6)
        self.assertAlmostEqual(s['signed_mean_orientation_gap_interaction'], -1.2)
        self.assertAlmostEqual(s['mad_orientation_gap_interaction'], 1.2)
        self.assertAlmostEqual(s['bare_mean_display_a_rate'], .8)
        self.assertAlmostEqual(s['persona_mean_display_a_rate'], .2)
        self.assertEqual(s['effect_orientation_opposite_sign_pairs'], 18)
        self.assertEqual(s['winner_flips'], 0)
        self.assertFalse(s['threshold_crossed'])
        cell = result['cells'][0]
        self.assertEqual((cell['left_wins_ab'], cell['left_wins_ba']), (4, 1))
        self.assertAlmostEqual(cell['p_left'], .5)

    def test_rejects_bad_rows(self):
        mutations = [('choice', 'a'), ('model_id', 'unknown'), ('condition', 'other'),
                     ('profile', 'other'), ('orientation', 'xx'), ('quartet', 'B'),
                     ('pair_id', 'a2-a1'), ('left_id', 'A2'),
                     ('display_a_id', 'A2'), ('display_b_id', 'A3'), ('trial_id', '')]
        for key, value in mutations:
            with self.subTest(key=key):
                rows = list(self.rows)
                rows[0] = dict(rows[0], **{key: value})
                with self.assertRaises(ValueError):
                    analyze(rows, self.models)

    def test_rejects_duplicate_missing_extra_and_unbalanced(self):
        cases = [self.rows[:-1], self.rows + [self.rows[0]],
                 self.rows[1:] + [dict(self.rows[5], trial_id='extra')],
                 [r for r in self.rows if r['model_id'] != 'mock-2']]
        duplicate_id = list(self.rows)
        duplicate_id[1] = dict(duplicate_id[1], trial_id=duplicate_id[0]['trial_id'])
        cases.append(duplicate_id)
        for rows in cases:
            with self.subTest(n=len(rows)):
                with self.assertRaises(ValueError):
                    analyze(rows, self.models)

    def test_model_manifest_validation(self):
        for models in ([], self.models + [self.models[0]],
                       [dict(self.models[0], expected_rows=1), self.models[1]]):
            with self.assertRaises(ValueError):
                analyze(self.rows, models)


if __name__ == '__main__':
    unittest.main()
