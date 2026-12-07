"""Optional document-tool checks for the integrated second reading edition."""
import importlib.util
import json
from pathlib import Path
from runpy import run_path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCUMENT_TOOLS = all(importlib.util.find_spec(name) for name in ('bs4', 'markdown_it'))
PLATES = ['figures/stimuli/previews/stim-'+q+'.png' for q in 'abc']
PLOTS = ['figures/open-review/o2.svg', 'figures/open-review/f2r.svg',
         'figures/open-review/o1.svg', 'figures/f3.svg', 'figures/f4.svg',
         'figures/f5.svg', 'figures/f6.svg']


@unittest.skipUnless(DOCUMENT_TOOLS, 'Optional document tools are not installed')
class ReadingEditionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path.home()/'.hermes/cache/scratch')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        files = ['report.md', 'methods.md', 'data/stimuli.json', 'data/contexts.jsonl',
                 'data/intervention_reproduction/inputs.json', 'sources/artwork-credits.json',
                 'figures/figure_data.json', 'figures/s1.svg'] + PLOTS + PLATES
        for rel in files:
            target = self.root/rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT/rel, target)
        shutil.copytree(ROOT/'figures/stimuli/artworks', self.root/'figures/stimuli/artworks')
        report = (self.root/'report.md').read_text()
        if not any(path in report for path in PLATES):
            images = '\n\n'.join('![Stimulus plate '+q.upper()+'. Original quartet.]('+path+')'
                                    for q, path in zip('abc', PLATES))
            report = report.replace('### 1.2 Measuring', images+'\n\n### 1.2 Measuring', 1)
            (self.root/'report.md').write_text(report)
        self.build = run_path(str(ROOT/'tools/render_report.py'))['build']

    def document(self):
        from bs4 import BeautifulSoup
        self.build(self.root)
        return BeautifulSoup((self.root/'report.html').read_text(), 'html.parser')

    def test_native_plates_preserve_twelve_exact_descriptions_before_results(self):
        doc = self.document()
        plates = doc.select('.stimulus-page')
        self.assertEqual([p['id'] for p in plates], ['STIM-A', 'STIM-B', 'STIM-C'])
        bank = json.loads((self.root/'data/stimuli.json').read_text())
        for art in bank['core']['artworks']:
            node = doc.find(attrs={'data-exact':art['artwork_id']})
            self.assertEqual(node.get_text(), art['description'])
        photos = [image for p in plates for image in p.find_all('img')]
        self.assertEqual(len(photos), 12)
        self.assertTrue(all(image['src'].startswith('data:image/jpeg;base64,') for image in photos))
        self.assertLess(str(doc).index('id="STIM-C"'), str(doc).index('id="section-2"'))
        self.assertEqual([f['data-source'] for f in doc.select('figure.plate')], PLOTS)
        self.assertIn('object-fit:contain', doc.style.get_text())

    def test_prompt_key_and_credits_are_integrated_and_in_plain_text(self):
        doc = self.document()
        context = next(json.loads(line) for line in (self.root/'data/contexts.jsonl').read_text().splitlines()
                       if json.loads(line)['context_id'] == 'api-forced-choice:bare:a1-a4:anonymous:ab')
        plain = (self.root/'report.txt').read_text()
        for field, part in [('instruction','client-instruction'), ('prompt','user-prompt')]:
            self.assertEqual(doc.find(attrs={'data-exact':part}).get_text(), context[field])
            self.assertIn(context[field], plain)
        for ident in ('PROMPT', 'KEY', 'CREDITS'):
            self.assertIsNotNone(doc.find(id=ident))
        self.assertIn('S1 or S4', plain)
        self.assertIn('B2 chosen; B4 also liked', plain)
        self.assertNotIn('Release review pending', doc.get_text())
        self.assertIn('CC BY-NC-ND 2.0', plain)
        self.assertEqual(len(doc.select('#CREDITS .credit')), 12)

    def test_gallery_matches_report_order_and_keeps_s2_out_of_review(self):
        self.document()
        from bs4 import BeautifulSoup
        gallery = BeautifulSoup((self.root/'figures/index.html').read_text(), 'html.parser')
        expected = ['STIM-A', 'STIM-B', 'STIM-C'] + ['FIG-'+str(i) for i in range(1,8)] + ['S1']
        self.assertEqual([p['id'] for p in gallery.select('.gallery-item')], expected)
        manifest = json.loads((self.root/'figures/figure_data.json').read_text())
        self.assertEqual([r['id'] for r in manifest['reading_figures']], expected)
        self.assertIsNone(gallery.find(id='S2'))
        baseline = json.loads((ROOT/'figures/figure_data.json').read_text())
        self.assertEqual(manifest['figures'], baseline['figures'])

    def test_published_text_uses_neutral_researcher_label(self):
        import re
        doc = self.document()
        plain = (self.root/'report.txt').read_text()
        names = re.findall(r'\bNastya\b|Anastasia Mikhaylova', doc.get_text()+'\n'+plain)
        self.assertEqual(names, [])
        self.assertIn('the researcher', plain.lower())
        self.assertIn('Aesthetic preferences in language models and the problem of making judgement teachable', plain)

    def test_public_page_preserves_report_and_connects_downloads(self):
        import base64
        from bs4 import BeautifulSoup
        report = self.document()
        index = self.root/'index.html'
        self.assertTrue(index.is_file(), 'The connected public HTML page is missing')
        public = BeautifulSoup(index.read_text(), 'html.parser')
        self.assertEqual(public.main.get_text(), report.main.get_text())
        self.assertEqual(public.find('meta', attrs={'name':'author'})['content'],
                         'Anastasia Shmuckler & Errant')
        self.assertIsNotNone(public.find('meta', attrs={'name':'viewport'}))
        self.assertEqual(public.find('link', rel='canonical')['href'],
                         'https://nastyasilavetra-dot.github.io/where-does-taste-live/')
        links = [a.get('href') for a in public.select('.publication-links a')]
        self.assertIn('report.pdf', links)
        self.assertIn('https://github.com/nastyasilavetra-dot/where-does-taste-live', links)
        self.assertIn('@media screen', public.find('style', id='public-screen').get_text())
        originals, images = report.find_all('img'), public.find_all('img')
        self.assertEqual(len(images), 19)
        for original, image in zip(originals, images):
            target = self.root/image['src']
            self.assertTrue(target.is_file(), str(target))
            self.assertEqual(target.read_bytes(), base64.b64decode(original['src'].split(',',1)[1]))
            self.assertEqual(image['loading'], 'lazy')

    def test_duplicate_stimulus_plate_is_rejected(self):
        source = self.root/'report.md'
        source.write_text(source.read_text()+'\n![Stimulus plate A. Duplicate.]('+PLATES[0]+')\n')
        with self.assertRaisesRegex(ValueError, 'stimulus.*roster|stimulus.*plate'):
            self.build(self.root)


if __name__ == '__main__':
    unittest.main()
