import json
import re
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
from analysis import figures,figure_draw

ROOT=Path(__file__).resolve().parents[1]
NS={'s':'http://www.w3.org/2000/svg'}


def luminance(color):
    rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    return .2126*v[0]+.7152*v[1]+.0722*v[2]


class FigureExportTests(unittest.TestCase):
    def test_white_readable_eight_figure_export(self):
        with tempfile.TemporaryDirectory()as temp:
            result=figures.run(ROOT,Path(temp))
            self.assertEqual([r['id']for r in result['figures']],['F1','F2','F3','F4','F5','F6','S1','S2'])
            self.assertEqual(result['verification']['status'],'PASS')
            for record in result['figures']:
                root=ET.parse(Path(temp)/record['filename']).getroot()
                first=root.find('s:rect',NS)
                self.assertEqual(first.attrib['fill'],'#ffffff')
                self.assertTrue(all(float(t.attrib.get('font-size','22'))>=20 for t in root.findall('s:text',NS)))
                self.assertTrue(record['caption'])
                for source in record['source_tables']:self.assertTrue((ROOT/source).exists(),source)
            self.assertTrue((Path(temp)/'index.html').is_file())
            self.assertTrue((Path(temp)/'captions.md').is_file())
            self.assertTrue((Path(temp)/'figure_data.json').is_file())
            records={r['id']:r for r in result['figures']}
            self.assertEqual(records['F1']['data']['later_artworks'],52)
            self.assertEqual(records['F1']['data']['later_contexts'],708)
            actual=json.loads((ROOT/'outputs/results.json').read_text())['interventions']['groups']
            self.assertEqual(records['F5']['data']['common_seven'][2]['mean_35b_pct'],actual['p94']['held_out']['own5']['mean_p_pct'])
            self.assertEqual(records['F5']['data']['fit_4b'][3]['target_higher'],9)
            self.assertEqual(records['S2']['data']['runs'][2]['selected_step'],51)
            self.assertEqual([r['mapped_cells']for r in records['F6']['data']['property_recovery']],[0,0,0])

    def test_learning_figure_retains_failed_calibration(self):
        with tempfile.TemporaryDirectory() as temp:
            records={r['id']:r for r in figures.run(ROOT,Path(temp))['figures']}
            data=records['F5']['data']
            self.assertIn('calibration',data)
            actual=json.loads((ROOT/'outputs/results.json').read_text())['interventions']['calibration']
            self.assertEqual(data['calibration'],{k:actual[k] for k in ('forwards','qualifying_settings','settings_count','status')})
            self.assertEqual(data['calibration']['qualifying_settings'],0)
            self.assertIn('0/510', (Path(temp)/'f5.svg').read_text())
            self.assertIn('outputs/tables/curator_calibration_settings.csv', records['F5']['source_tables'])

    def test_property_panel_defines_model_wordings_and_positive_sides(self):
        with tempfile.TemporaryDirectory() as temp:
            records={r['id']:r for r in figures.run(ROOT,Path(temp))['figures']}
            svg=ET.parse(Path(temp)/'f5.svg').getroot()
            text=' '.join(t.text or '' for t in svg.findall('.//s:text',NS))
            for label in ('Four directions agree; colour reverses', 'Qwen3.5-4B',
                          'training vocabulary / paraphrase', 'Positive:', 'Saturated',
                          'High', 'transitions', 'W1/W2', 'Violins', 'Standing figures',
                          'Annunciations', 'Nonfigurative'):
                self.assertIn(label,text)
            actual=json.loads((ROOT/'outputs/results.json').read_text())
            self.assertEqual(records['F5']['data']['property_cells'],
                             actual['interventions']['groups']['p84']['pair_cells'])

    def test_transport_magnifier_is_connected_to_both_source_panels(self):
        with tempfile.TemporaryDirectory() as temp:
            records={r['id']:r for r in figures.run(ROOT,Path(temp))['figures']}
            svg=ET.parse(Path(temp)/'f6.svg').getroot()
            for panel,target in (('A','A4'),('B','C4')):
                group=svg.find("s:g[@id='transport-zoom-source-"+panel+"']",NS)
                self.assertIsNotNone(group)
                self.assertEqual(group.attrib['data-target'],target)
                self.assertEqual(group.attrib['data-inset'],'C')
                self.assertIsNotNone(group.find('s:rect',NS))
                self.assertIsNotNone(group.find('s:polyline',NS))
            inset=svg.find("s:g[@id='transport-zoom-inset']",NS)
            self.assertIsNotNone(inset)
            self.assertEqual((inset.attrib['data-min-pp'],inset.attrib['data-max-pp']),('-1','2'))
            self.assertIsNotNone(inset.find('s:rect',NS))
            self.assertEqual([r['native_cells'] for r in records['F6']['data']['property_recovery']],[8,6,3])
            self.assertEqual([r['mapped_cells'] for r in records['F6']['data']['property_recovery']],[0,0,0])
            self.assertIn('same mapped/random values',records['F6']['caption'])

    def test_heatmap_text_contrast(self):
        for value in range(101):
            bg=figure_draw.heat_color(value,100);fg=figure_draw.heat_text_color(value,100)
            a,b=sorted((luminance(bg),luminance(fg)))
            self.assertGreaterEqual((b+.05)/(a+.05),4.5,(value,bg,fg))

    def test_all_captions_and_figure_notes_use_direct_descriptions(self):
        from analysis import open_baseline_figures
        banned=re.compile(r"\b(?:not|no|neither|cannot|without|caveats?|limitations?)\b|rather than|instead of|doesn['’]t",re.I)
        with tempfile.TemporaryDirectory()as temp:
            records=figures.run(ROOT,Path(temp)/'main')['figures']
            records+=open_baseline_figures.run(ROOT,Path(temp)/'open')['figures']
            self.assertEqual(len(records),11)
            for record in records:
                with self.subTest(figure=record['id']):
                    folder='open'if record['id']in ('F2R','O1','O2')else'main'
                    svg=ET.parse(Path(temp)/folder/record['filename']).getroot()
                    notes=' '.join(t.text or ''for t in svg.findall('s:text',NS))
                    self.assertNotRegex(record['caption'],banned)
                    self.assertNotRegex(notes,banned)


if __name__=='__main__':unittest.main()
