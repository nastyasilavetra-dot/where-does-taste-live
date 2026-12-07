"""The reading guide preserves the actual instrument and source-work identities."""
import importlib.util
import json
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GuideParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = {}
        self.active = None
        self.pages = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section' and 'page' in (attrs.get('class') or '').split():
            self.pages.append(attrs['id'])
        if 'data-exact' in attrs:
            self.active = attrs['data-exact']
            self.parts[self.active] = ''
        if tag == 'img':
            self.images.append(attrs)

    def handle_data(self, data):
        if self.active:
            self.parts[self.active] += data

    def handle_endtag(self, tag):
        if self.active and tag in ('p', 'pre'):
            self.active = None


class StimulusGuideTests(unittest.TestCase):
    def test_exact_stimuli_prompt_and_complete_review_booklet(self):
        spec = importlib.util.find_spec('analysis.stimulus_guide')
        self.assertIsNotNone(spec, 'The stimulus-guide builder is missing')
        from analysis import stimulus_guide
        core = json.loads((ROOT / 'data/stimuli.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp)
            result = stimulus_guide.run(ROOT, target)
            parser = GuideParser()
            parser.feed((target / 'index.html').read_text())
            self.assertEqual(parser.pages, ['STIM-A', 'STIM-B', 'STIM-C', 'PROMPT', 'KEY', 'CREDITS'])
            self.assertEqual(len(result['figures']), 6)
            self.assertEqual(len(parser.images), 12)
            for artwork in core['core']['artworks']:
                self.assertEqual(parser.parts[artwork['artwork_id']], artwork['description'])
            context = next(json.loads(line) for line in (ROOT / 'data/contexts.jsonl').read_text().splitlines()
                           if json.loads(line)['context_id'] == stimulus_guide.PROMPT_CONTEXT)
            self.assertEqual(parser.parts['client-instruction'], context['instruction'])
            self.assertEqual(parser.parts['user-prompt'], context['prompt'])
            self.assertIn('object-fit:contain', (target / 'index.html').read_text())
            self.assertTrue(all(image['src'].startswith('data:image/jpeg;base64,') for image in parser.images))
            self.assertEqual(result['preferences'], core['human_preferences'])
            self.assertEqual(result['release_review'], [])
            self.assertEqual(len(result['artwork_ids']), 12)
            plain = (target / 'stimulus-guide.txt').read_text()
            self.assertIn(context['prompt'], plain)
            for artwork in core['core']['artworks']:
                self.assertIn(artwork['description'], plain)

    def test_rejects_credit_identity_drift(self):
        from analysis import stimulus_guide
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'data').mkdir()
            (root / 'sources').mkdir()
            shutil.copyfile(ROOT / 'data/stimuli.json', root / 'data/stimuli.json')
            credits = json.loads((ROOT / 'sources/artwork-credits.json').read_text())
            credits['artworks']['A1']['artist'] = 'Gustave Courbet'
            (root / 'sources/artwork-credits.json').write_text(json.dumps(credits))
            with self.assertRaisesRegex(ValueError, 'A1.*identity'):
                stimulus_guide.run(root, root / 'guide')

    def test_renderer_preserves_default_and_rejects_nonlocal_pdf_names(self):
        import inspect
        from runpy import run_path
        render = run_path(str(ROOT / 'tools/render_figures.py'))['render']
        self.assertEqual(inspect.signature(render).parameters['pdf_name'].default,
                         'wdtl-figures-review.pdf')
        for name in ('../escape.pdf', '/outside.pdf', 'not-a-pdf.txt'):
            with self.assertRaisesRegex(ValueError, 'local .pdf filename'):
                render(ROOT, Path('/nonexistent-chrome'), ROOT, pdf_name=name)


if __name__ == '__main__':
    unittest.main()
