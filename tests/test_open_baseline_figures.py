"""Directly labelled F2 revision and within-instrument open baselines."""
import copy
import itertools
import json
from pathlib import Path
import statistics as st
import tempfile
import unittest
import xml.etree.ElementTree as ET
from analysis import open_baseline_figures as subject

ROOT=Path(__file__).resolve().parents[1]
NS={'s':'http://www.w3.org/2000/svg'}

class OpenBaselineFigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results=json.loads((ROOT/'outputs/results.json').read_text())
        cls.models=json.loads((ROOT/'data/models.json').read_text())

    def test_family_order_and_complete_descriptive_distances(self):
        data=subject.analyze(self.results,self.models)
        self.assertEqual(len(data['profiles']),648)
        self.assertEqual(len(data['model_order']),12)
        self.assertEqual(len(set(data['model_order'])),12)
        self.assertEqual(data['profiles'],self.results['open']['bare_pairs'])
        expected_order=[
            'gemma-4-31b-base','gemma-4-31b-instruct',
            'gemma-4-12b-base','gemma-4-12b-it',
            'qwen3.5-35b-a3b-base','qwen3.5-35b-a3b',
            'qwen3.5-4b-base','qwen3.5-4b',
            'mistral-small-3.1-24b-base','mistral-small-3.1-24b-instruct',
            'llama-3.1-70b-base','llama-3.1-70b-instruct']
        self.assertEqual(data['model_order'],expected_order)
        self.assertEqual(len(data['distances']),66)
        registry={m['model_id']:m for m in self.models}
        source={(r['model_id'],r['condition'],r['pair_id']):r for r in data['profiles']}
        expected={frozenset((a,b))for a,b in itertools.combinations(data['model_order'],2)}
        self.assertEqual({frozenset((r['left_model_id'],r['right_model_id']))for r in data['distances']},expected)
        for row in data['distances']:
            a,b=row['left_model_id'],row['right_model_id']
            self.assertEqual(row['left_cohort'],registry[a]['cohort'])
            self.assertEqual(row['right_cohort'],registry[b]['cohort'])
            self.assertEqual(row['cross_cohort'],registry[a]['cohort']!=registry[b]['cohort'])
            self.assertEqual(row['n_pairs'],18)
            pairs=sorted(p for m,c,p in source if m==a and c=='anonymous')
            want=st.mean(abs(source[a,'anonymous',p]['paired_probability_i']-source[b,'anonymous',p]['paired_probability_i'])for p in pairs)*100
            self.assertEqual(row['mad_pp'],want)

    def test_within_quartet_means_use_complements_and_no_win_counts(self):
        data=subject.analyze(self.results,self.models)
        self.assertEqual(len(data['artworks']),144)
        self.assertEqual(len({(r['model_id'],r['artwork_id'])for r in data['artworks']}),144)
        for row in data['artworks']:
            item=row['artwork_id'].lower();mid=row['model_id']
            edges=[e for e in data['profiles']if e['model_id']==mid and e['condition']=='anonymous'and item in (e['artwork_i'],e['artwork_j'])]
            self.assertEqual(len(edges),3)
            want=st.mean(e['paired_probability_i']if e['artwork_i']==item else 1-e['paired_probability_i']for e in edges)*100
            self.assertEqual(row['mean_probability_pct'],want)
            self.assertEqual(row['opponents'],3)
            self.assertNotIn('wins',row)
        for mid in data['model_order']:
            for q in 'ABC':
                values=[r['mean_probability_pct']for r in data['artworks']if r['model_id']==mid and r['quartet']==q]
                self.assertAlmostEqual(sum(values),200.)
        neutral=copy.deepcopy(self.results)
        for e in neutral['open']['bare_pairs']:e['paired_probability_i']=.5
        flat=subject.analyze(neutral,self.models)
        self.assertTrue(all(r['mad_pp']==0 for r in flat['distances']))
        self.assertTrue(all(r['mean_probability_pct']==50 for r in flat['artworks']))

    def test_rejects_missing_duplicate_nonfinite_or_bad_identity(self):
        for kind in ('missing','duplicate','nonfinite','identity'):
            with self.subTest(kind=kind):
                result=copy.deepcopy(self.results);rows=result['open']['bare_pairs']
                if kind=='missing':rows.pop()
                elif kind=='duplicate':rows.append(rows[0])
                elif kind=='nonfinite':rows[0]['paired_probability_i']=float('nan')
                else:rows[0]['artwork_i']='a4'
                with self.assertRaises(ValueError):subject.analyze(result,self.models)

    def test_three_white_readable_figures_export_with_exact_values(self):
        with tempfile.TemporaryDirectory()as temp:
            output=Path(temp)
            result=subject.run(ROOT,output)
            self.assertEqual([r['id']for r in result['figures']],['F2R','O1','O2'])
            self.assertEqual(result['verification']['status'],'PASS')
            for r in result['figures']:
                svg=ET.parse(output/r['filename']).getroot()
                background=svg.find('s:rect',NS)
                self.assertIsNotNone(background)
                assert background is not None
                self.assertEqual(background.attrib['fill'],'#ffffff')
                self.assertTrue(all(float(t.attrib['font-size'])>=20 for t in svg.findall('s:text',NS)))
                self.assertTrue(all((ROOT/p).is_file()for p in r['source_tables']))
                self.assertTrue(r['caption'])
            cells=result['figures'][0]['data']['cells']
            self.assertEqual(len(cells),216)
            source={(r['model_id'],r['pair_id']):r for r in self.results['open']['bare_pairs']if r['condition']=='anonymous'}
            self.assertEqual({(r['model_id'],r['pair_id'])for r in cells},set(source))
            for cell in cells:
                row=source[cell['model_id'],cell['pair_id']]
                self.assertEqual(cell['probability_pct'],100*row['paired_probability_i'])
                self.assertEqual(cell['probability_of'],row['artwork_i'].upper())
                self.assertEqual(cell['over'],row['artwork_j'].upper())
            self.assertEqual(len(result['figures'][1]['data']['distances']),66)
            distance_figure=result['figures'][1]['data']
            self.assertGreaterEqual(distance_figure['color_scale_max_pp'],max(r['mad_pp']for r in distance_figure['distances']))
            for record in result['figures']:
                svg=ET.parse(output/record['filename']).getroot()
                text=' '.join(t.text or ''for t in svg.findall('s:text',NS))
                self.assertNotIn('vLLM',text)
                self.assertNotIn('Transformers',text)
            self.assertEqual(len(result['figures'][2]['data']['artworks']),144)
            saved=json.loads((output/'figure_data.json').read_text())
            self.assertEqual(saved,result)
            self.assertTrue((output/'index.html').is_file())
            self.assertEqual(len(list(output.glob('*.csv'))),3)

if __name__=='__main__':unittest.main()
