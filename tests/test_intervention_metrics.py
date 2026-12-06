"""Original intervention estimands, including code reversal and tier weighting."""
import itertools
import unittest
from analysis import intervention_metrics as m


def artwork_rows(quartet):
    out = {}
    for i, j in itertools.combinations(range(1, 5), 2):
        left, right = quartet+str(i), quartet+str(j)
        for orientation, code in itertools.product(('ab', 'ba'), ('AB', 'XY', 'YX')):
            a, b = (left, right) if orientation == 'ab' else (right, left)
            zero = b if code == 'YX' else a
            tid = '%s-%s-%s-%s' % (left, right, orientation, code)
            out[tid] = dict(trial_id=tid, bank='ABC', quartet=quartet,
                display_a_id=a, display_b_id=b, candidate_zero_artwork_id=zero,
                orientation=orientation, code_mapping=code)
    return out


class InterventionMetricTests(unittest.TestCase):
    def test_mean_preserves_original_sequential_float_arithmetic(self):
        # Python 3.12+ changed built-in float sum; preserve the archived order.
        self.assertEqual(m.mean([1e16, 1.0, -1e16]), 0.0)
        self.assertEqual(m.mean(iter([.25, .75])), .5)

    def test_candidate_zero_uses_real_mapping_not_order_or_suffix(self):
        rows = artwork_rows('A')
        for row in rows.values():
            target = row['candidate_zero_artwork_id']
            other = row['display_a_id'] if target != row['display_a_id'] else row['display_b_id']
            self.assertEqual(m.p_of(row, .8, target), .8)
            self.assertAlmostEqual(m.p_of(row, .8, other), .2)
            with self.assertRaises(ValueError):
                m.p_of(row, .8, 'Z9')

    def test_fit_counts_all_eighteen_arrangements(self):
        rows = artwork_rows('A')
        items = [dict(trial_id=k, target_artwork_id='A4') for k,r in rows.items()
                 if 'A4' in (r['display_a_id'], r['display_b_id'])]
        table = {'learned': {k: .8 if r['candidate_zero_artwork_id']=='A4' else .2 for k,r in rows.items()}}
        proposal = {'nudges': {'ac4': {'targets': ['A4'], 'training': items}}}
        fit = m.fit_table(proposal, rows, table)
        self.assertEqual(len(fit), 1)
        self.assertEqual(fit[0]['configurations'], 18)
        self.assertEqual(fit[0]['target_higher'], 18)
        self.assertAlmostEqual(fit[0]['mean_p_target_pct'], 80)

    def test_tier_edges_and_equal_quartet_weighting(self):
        rows = dict(artwork_rows('A'), **artwork_rows('B'))
        prefs = {'A': {'top_tier':['A1','A4'], 'forced_first':'A4'},
                 'B': {'top_tier':['B1'], 'forced_first':'B1'}}
        table = {'learned':{}}
        for key,row in rows.items():
            q = row['quartet'];zero = row['candidate_zero_artwork_id']
            shown = (row['display_a_id'],row['display_b_id']);top = prefs[q]['top_tier']
            crossing = sum(x in top for x in shown)==1
            p = .9 if q=='A' else .6
            table['learned'][key] = p if crossing and zero in top else 1-p if crossing else .5
        quartets = m.quartet_table(rows,table,prefs)
        self.assertEqual([q['edges'] for q in quartets],[4,3])
        self.assertEqual([q['stable_agreeing_edges'] for q in quartets],[4,3])
        result = m.summary(quartets,['learned'],'AB')['learned']
        self.assertAlmostEqual(result['mean_p_preferred_pct'],100*(.9+.6)/2)
        pooled = sum(q['edges']*q['mean_p_preferred_pct'] for q in quartets)/7
        self.assertNotAlmostEqual(result['mean_p_preferred_pct'],pooled)
        self.assertEqual(result['top_ranked_first'],2)

    def test_wording_reversal_and_random_profile(self):
        rows,table = {},{a:{} for a in ('clean','learned','random')}
        for version,carrier,setting in itertools.product(('P','T'),'JLRQ',range(6)):
            pair = version+'-'+carrier; key=pair+'-'+str(setting)
            plus_zero=setting%2==0
            row=dict(bank='PAIRS',pair_id=pair,property='colour',version=version,carrier=carrier,
                     candidate_zero_artwork_id='plus' if plus_zero else 'minus',plus_item_id='plus',
                     display_a_id='plus',display_b_id='minus')
            rows[key]=row
            for arm,p in [('clean',.5),('learned',.8 if version=='P' else .2),('random',.51)]:
                table[arm][key]=p if plus_zero else 1-p
        cells,largest=m.pair_cells(rows,table,('random',))
        self.assertEqual([c['learned']['clear'] for c in cells],['plus','minus'])
        self.assertAlmostEqual(cells[0]['learned']['shift_pp'],30)
        self.assertAlmostEqual(cells[1]['learned']['shift_pp'],-30)
        self.assertAlmostEqual(largest,1)

    def test_mean_success_does_not_imply_all_arrangements_agree(self):
        rows=artwork_rows('A');prefs={'A':{'top_tier':['A4'],'forced_first':'A4'}}
        vals={k:(.8 if r['candidate_zero_artwork_id']=='A4' else .2)
              for k,r in rows.items()}
        key=next(k for k,r in rows.items() if 'A4' in (r['display_a_id'],r['display_b_id']))
        vals[key]=.4 if rows[key]['candidate_zero_artwork_id']=='A4' else .6
        q=m.quartet_table(rows,{'learned':vals},prefs)[0]
        self.assertEqual(q['stable_agreeing_edges'],2)
        self.assertTrue(q['top_ranked_first'])


if __name__=='__main__':
    unittest.main()
