"""Score-level coverage, original headline references and failure detection."""
import copy
import json
from pathlib import Path
import unittest
from analysis import interventions

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/intervention_reproduction'


class InterventionReproductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=json.loads((BASE/'inputs.json').read_text())
        cls.scores=[json.loads(s) for s in (BASE/'scores.jsonl').read_text().splitlines()]

    def test_complete_scientific_coverage(self):
        result=interventions.analyze(ROOT)
        self.assertEqual(result['verification']['status'],'PASS')
        self.assertEqual(set(result['groups']),{'p77','p79','p80','p81','p83','p84',*('p'+str(i) for i in range(85,95))})
        self.assertEqual(result['verification']['unique_score_records'],25128)
        self.assertEqual(result['calibration']['settings_count'],510)
        self.assertEqual(result['calibration']['forwards'],6120)
        self.assertEqual(result['calibration']['status'],'NO_USABLE_SETTING')
        self.assertGreater(result['verification']['checked_reference_scalars'],1000)
        self.assertEqual(result['groups']['p94']['verdict'],'TASTE_SPECIFIC')
        self.assertEqual(result['groups']['p93']['verdict'],'NOT_LEARNED')
        self.assertEqual(result['groups']['p92']['verdict'],'NOT_LEARNED')
        self.assertEqual(result['groups']['p90']['verdict'],'DOES_NOT_CARRY_OVER')
        self.assertEqual(result['groups']['p91']['settings']['L19x1']['transfer_verdict'],'DOES_NOT_CARRY_OVER')
        self.assertEqual(len(result['groups']['p91']['settings']['L19x1']['native_profile_cells']),8)
        self.assertEqual(result['groups']['p89']['held_out_quartets'],'FITGMZ')
        b2=result['groups']['p77']['target_diagnostics']['B2']
        self.assertEqual(b2['baseline']['wins'],9)
        self.assertEqual(b2['learned']['wins'],18)
        p83=result['groups']['p83']
        self.assertNotAlmostEqual(p83['pooled_edges']['learned']['mean_p_preferred']*100,
                                  p83['held_out_summary']['learned']['mean_p_preferred_pct'])
        curve=result['groups']['p94']['training']['own5']
        self.assertEqual(curve['chosen_step'],51)
        self.assertEqual(curve['chosen_step'],curve['min_step'])
        from analysis import intervention_tables
        table=intervention_tables.tables(result,self.inputs)['intervention_held_out']
        with self.subTest('original endpoint labels'):
            p90=[r for r in table if r['packet']=='p90']
            seven=[r for r in table if r['packet']=='p91' and r['evaluation_quartets']=='FISTGMZ']
            ten=[r for r in table if r['packet']=='p91' and r['evaluation_quartets']=='PNUFISTGMZ']
            self.assertTrue(p90 and seven and ten)
            self.assertFalse(any(r['primary_in_original'] for r in p90+seven))
            self.assertTrue(all(r['primary_in_original'] for r in ten))
        with self.subTest('effective training metadata'):
            group=self.inputs['groups']['p94']
            self.assertNotIn('intervention',group['recipe'])
            self.assertNotIn('gradient_accumulation_examples',group['recipe']['optimizer'])
            effective=group['effective_training']['own5']
            self.assertEqual(effective['layer'],19)
            self.assertEqual(effective['parameters'],2048)
            self.assertEqual(effective['gradient_accumulation_examples'],90)
            self.assertEqual(effective['selection'],'best_training_loss')

    def test_validation_duplicate_missing_nonfinite_and_mapping(self):
        good=interventions.validate_inputs(self.inputs,self.scores)
        self.assertEqual(len(good),52)
        for rows in [self.scores+[self.scores[0]], self.scores[1:]]:
            with self.assertRaises(ValueError):interventions.validate_inputs(self.inputs,rows)
        for key,value in [('p',float('nan')),('mass',-1),('p',.123456),('slot_valid','true')]:
            bad=[dict(self.scores[0],**{key:value})]+self.scores[1:]
            with self.assertRaises(ValueError):interventions.validate_inputs(self.inputs,bad)
        bad_input=copy.deepcopy(self.inputs)
        first=next(iter(bad_input['rows']))
        bad_input['rows'][first]['candidate_zero_artwork_id']='NOT-SHOWN'
        with self.assertRaises(ValueError):interventions.validate_inputs(bad_input,self.scores)

    def test_score_change_is_detected_by_reference_gate(self):
        # A valid probability change must not slip through by recycling an oracle.
        from tempfile import TemporaryDirectory
        import shutil,math
        with TemporaryDirectory() as temp:
            target=Path(temp)
            shutil.copytree(ROOT/'data',target/'data')
            changed=[dict(r) for r in self.scores]
            row=next(r for r in changed if self.inputs['series'][r['series_id']]['cohort']=='Qwen35B-native')
            row.update(p=.6,mass=.8,logp_a=math.log(.48),logp_b=math.log(.32))
            (target/'data/intervention_reproduction/scores.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in changed))
            with self.assertRaises(ValueError):interventions.analyze(target)
            # Packet77's original fitting endpoint requires valid answer slots,
            # not just p(target) > .5. A changed validity flag must fail the gate.
            changed=[dict(r) for r in self.scores]
            sid=self.inputs['groups']['p77']['arms']['learned'][0]
            tid=self.inputs['groups']['p77']['fits']['A4/C4']['training'][0]['trial_id']
            record=next(r for r in changed if r['series_id']==sid and r['trial_id']==tid)
            record['slot_valid']=False
            (target/'data/intervention_reproduction/scores.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in changed))
            with self.assertRaises(ValueError):interventions.analyze(target)


if __name__=='__main__':unittest.main()
