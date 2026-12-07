"""Exact-reference checks, including independent labelled-allocation enumeration."""
import collections
import itertools
import json
from pathlib import Path
import unittest
from analysis import api_models, api_noise, reproduce
from test_api_models import fixture

ROOT = Path(__file__).resolve().parents[1]


def enumeration_reference(pair):
    a_ab, a_ba, b_ab, b_ba = pair
    allocations = []
    for total in (a_ab + b_ab, a_ba + b_ba):
        binary = [1] * total + [0] * (10 - total)
        allocations.append(collections.Counter(
            sum(binary[i] for i in indices)
            for indices in itertools.combinations(range(10), 5)))
    weights = collections.Counter()
    for x, nx in allocations[0].items():
        for y, ny in allocations[1].items():
            weights[abs(2 * (x+y) - sum(pair))] += nx * ny
    total = sum(weights.values())
    def quantile(percent):
        cumulative = 0
        for units, count in sorted(weights.items()):
            cumulative += count
            if cumulative * 100 >= percent * total:
                return units / 10
    return dict(n_pairs=1, n_strata=2,
                observed_mad=abs(a_ab+a_ba-b_ab-b_ba)/10,
                reference_mean_mad=sum(k*v for k,v in weights.items())/(10*total),
                reference_median_mad=quantile(50),
                reference_p95_mad=quantile(95),
                reference_support_size=len(weights))


class ApiNoiseTests(unittest.TestCase):
    def test_rejects_empty_or_invalid_counts(self):
        for rows in ([], [(0, 0, 0)], [(0, 0, 0, 6)],
                     [(0, 0, -1, 0)], [(True, 0, 0, 0)],
                     [(0.5, 0, 0, 0)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                api_noise.mad_reference(rows)

    def test_exact_single_pair_against_labelled_assignments(self):
        for pair in ((0, 0, 5, 5), (1, 4, 3, 2), (0, 2, 1, 3)):
            with self.subTest(pair=pair):
                expected = enumeration_reference(pair)
                self.assertEqual(api_noise.mad_reference([pair]), expected)

    def test_preserves_order_before_absolute_value(self):
        # Both groups always choose display A. Pooling orders would invent noise.
        expected = dict(n_pairs=1, n_strata=2, observed_mad=0.0,
                        reference_mean_mad=0.0, reference_median_mad=0.0,
                        reference_p95_mad=0.0, reference_support_size=1)
        self.assertEqual(api_noise.mad_reference([(5, 0, 5, 0)]), expected)
        # A conditioned distribution can also be degenerate away from zero.
        nonzero = api_noise.mad_reference([(0, 0, 0, 1)])
        self.assertEqual(nonzero.get('reference_mean_mad'), .1)
        self.assertEqual(nonzero.get('reference_p95_mad'), .1)
        self.assertEqual(nonzero.get('reference_support_size'), 1)

    def test_exact_two_pair_convolution(self):
        self.assertEqual(api_noise.mad_reference([(0, 0, 1, 1)] * 2),
                         dict(n_pairs=2, n_strata=4, observed_mad=.2,
                              reference_mean_mad=.1, reference_median_mad=.1,
                              reference_p95_mad=.2, reference_support_size=3))

    def test_complete_roster_and_existing_estimands(self):
        rows, models = fixture()
        result = api_noise.analyze(iter(rows), models)
        contrasts = result.get('contrasts', [])
        self.assertEqual(len(contrasts), 29 * len(models))
        self.assertEqual(collections.Counter(r['contrast_kind'] for r in contrasts),
                         {'persona_vs_bare': 15 * len(models),
                          'role_vs_attentive': 12 * len(models),
                          'attribution_vs_anonymous': 2 * len(models)})
        old = api_models.analyze(rows, models)
        index = {(r['system_id'], r['persona_id'], r['condition']): r
                 for r in old['persona_summaries']}
        for row in contrasts:
            self.assertEqual(row['n_pairs'], 18)
            self.assertEqual(row['n_strata'], 36)
            self.assertLessEqual(row['reference_mean_mad'], row['reference_p95_mad'])
            if row['contrast_kind'] == 'persona_vs_bare':
                expected = index[row['system_id'], row['comparison_profile'],
                                 row['comparison_condition']]['mad_c_minus_b']
                self.assertAlmostEqual(row['observed_mad'], expected, places=14)
            self.assertNotIn('significant', row)
            self.assertNotIn('p_value', row)
        with self.assertRaises(ValueError):
            api_noise.analyze(rows[:-1], models)

    def test_saved_panel_matches_every_original_movement(self):
        models = json.loads((ROOT/'data/models.json').read_text())
        rows = [json.loads(s) for s in (ROOT/'data/api_observations.jsonl').read_text().splitlines()]
        got = api_noise.analyze(rows, models)
        self.assertEqual(len(got.get('contrasts', [])), 232)
        old = api_models.analyze(rows, models)
        index = {(r['system_id'], r['persona_id'], r['condition']): r
                 for r in old['persona_summaries']}
        attrs = {(r['system_id'], r['condition_one']): r
                 for r in reproduce.api_attribution(old['cells'])
                 if r['condition_zero'] == 'anonymous'}
        for r in got['contrasts']:
            kind = r['contrast_kind']
            if kind == 'persona_vs_bare':
                expected = index[r['system_id'], r['comparison_profile'],
                                 r['comparison_condition']]['mad_c_minus_b']
            elif kind == 'role_vs_attentive':
                expected = index[r['system_id'], r['comparison_profile'],
                                 r['comparison_condition']]['mad_c_minus_attentive']
            else:
                expected = attrs[r['system_id'], r['comparison_condition']]['mad_condition_movement']
            self.assertAlmostEqual(r['observed_mad'], expected, places=14)
        opus = next(r for r in got['contrasts'] if r['system_id'] == 'claude-opus-4.6'
                    and r['contrast_kind'] == 'persona_vs_bare'
                    and r['comparison_profile'] == 'maker'
                    and r['comparison_condition'] == 'anonymous')
        self.assertEqual(opus['reference_source_ids'], 's048')
        self.assertEqual(opus['comparison_source_ids'], 's050|s052')


if __name__ == '__main__':
    unittest.main()
