"""Focused, source-backed contracts for the two API figures."""
import importlib
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
IDS = ['claude-opus-4.6', 'claude-sonnet-4.5', 'gemini-3.1-pro-preview',
       'gemini-3.7-flash', 'gpt-5.6-sol', 'gpt-5.6-luna',
       'deepseek-v4.1-flash-1017', 'mistral-large-4-0']


class ApiFiguresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = json.loads((ROOT / 'outputs/results.json').read_text())
        cls.models = json.loads((ROOT / 'data/models.json').read_text())

    def figures(self):
        # Missing builders are an explicit behavioral failure, not an import error.
        try:
            module = importlib.import_module('analysis.figures_api')
        except ModuleNotFoundError as error:
            if error.name != 'analysis.figures_api':
                raise
            self.fail('API figure builder must return F3 and F4 from real results')
        return module.build(self.results, self.models)

    def test_contract_white_svg_and_legibility(self):
        figures = self.figures()
        self.assertEqual([f['id'] for f in figures], ['F3', 'F4'])
        for figure in figures:
            self.assertEqual(set(figure), {'id', 'title', 'svg', 'caption', 'source_tables', 'data'})
            root = ET.fromstring(figure['svg'])
            self.assertLessEqual(float(root.attrib['width']), 1440)
            self.assertLessEqual(float(root.attrib['height']), 850)
            ns = {'s': 'http://www.w3.org/2000/svg'}
            background = root.find('s:rect', ns)
            self.assertIsNotNone(background)
            assert background is not None
            self.assertEqual(background.attrib['fill'], '#ffffff')
            texts = root.findall('.//s:text', ns)
            self.assertTrue(all(float(t.attrib['font-size']) >= 20 for t in texts))
            self.assertNotIn(figure['title'], [t.text for t in texts])
            for table in figure['source_tables']:
                self.assertTrue((ROOT / table).is_file(), table)
            self.assertEqual(figure['data']['model_ids'], IDS)

    def test_f3_all_distances_and_win_rates_are_source_values(self):
        figure = self.figures()[0]
        api = self.results['api']
        data = figure['data']
        matrix = data['distance_matrix_pp']
        self.assertEqual([len(row) for row in matrix], [8] * 8)
        for i in range(8):
            self.assertEqual(matrix[i][i], 0)
        pairs = [r for r in api['bare_similarities'] if r['condition'] == 'anonymous']
        self.assertEqual(len(pairs), 28)
        for row in pairs:
            i, j = IDS.index(row['system_a']), IDS.index(row['system_b'])
            self.assertEqual(matrix[i][j], row['mad'] * 100)
            self.assertEqual(matrix[j][i], row['mad'] * 100)
        rows = [r for r in api['artwork_win_counts']
                if r['profile'] == 'bare' and r['condition'] == 'anonymous']
        self.assertEqual(len(data['artwork_rows']), 96)
        self.assertCountEqual(data['artwork_rows'], rows)
        for i, model in enumerate(IDS):
            for j, artwork in enumerate(data['artwork_ids']):
                row = next(r for r in rows if r['system_id'] == model and r['artwork'] == artwork)
                self.assertEqual(data['artwork_win_rates_pct'][i][j], row['wins'] / row['trials'] * 100)
                self.assertEqual(row['trials'], 30)
        self.assertIn('C4', figure['caption'])
        self.assertIn('25', figure['svg'])

    def test_f4_exact_source_coverage_and_practical_reference(self):
        figure = self.figures()[1]
        data, api = figure['data'], self.results['api']
        expected = {
            'persona_rows': [r for r in api['persona_summaries'] if r['condition'] == 'anonymous'],
            'order_rows': [r for r in api['orientation_diagnostics'] if r['condition'] == 'anonymous'],
            'c4_rows': [r for r in api['artwork_win_counts'] if r['condition'] == 'anonymous'
                        and r['profile'] in ('bare', 'maker') and r['artwork'] == 'C4'],
            'attribution_rows': [r for r in api['attribution_movement'] if r['profile_id'] == 'bare'
                                 and r['condition_zero'] == 'anonymous'
                                 and r['condition_one'] in ('correct', 'permuted')],
        }
        for key, count in [('persona_rows', 40), ('order_rows', 48), ('c4_rows', 16), ('attribution_rows', 16)]:
            self.assertEqual(len(data[key]), count)
            self.assertCountEqual(data[key], expected[key])
        for i, model in enumerate(IDS):
            for j, role in enumerate(data['role_ids']):
                row = next(r for r in expected['persona_rows'] if r['system_id'] == model and r['persona_id'] == role)
                self.assertEqual(data['persona_matrix_pp'][i][j], row['mad_c_minus_b'] * 100)
            for j, profile in enumerate(['bare'] + data['role_ids']):
                row = next(r for r in expected['order_rows'] if r['system_id'] == model and r['profile'] == profile)
                self.assertEqual(data['order_matrix_pp'][i][j], row['mean_order_gap'] * 100)
        text = ' '.join(ET.fromstring(figure['svg']).itertext()).lower()
        self.assertIn('0.20', text)
        self.assertIn('practical', text)
        self.assertIn('original practical reference', text)
        self.assertNotIn('p-value', text)
        self.assertNotIn('prestige', text)


if __name__ == '__main__':
    unittest.main()
