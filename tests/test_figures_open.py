"""Real-data contracts for the two open-checkpoint figures."""
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from analysis.figures_open import build

ROOT = Path(__file__).resolve().parents[1]
NS = {"s": "http://www.w3.org/2000/svg"}


class OpenFiguresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = json.loads((ROOT / "outputs/results.json").read_text())
        cls.models = json.loads((ROOT / "data/models.json").read_text())
        cls.figures = build(cls.results, cls.models)

    def test_exact_two_figures_and_readable_white_svg(self):
        self.assertEqual([f["id"] for f in self.figures], ["F2", "S1"])
        for figure in self.figures:
            self.assertEqual(set(figure), {"id", "title", "svg", "caption", "source_tables", "data"})
            svg = ET.fromstring(figure["svg"])
            self.assertLessEqual(float(svg.attrib["width"]), 1440)
            self.assertLessEqual(float(svg.attrib["height"]), 850)
            background = svg.find("s:rect", NS)
            self.assertIsNotNone(background)
            assert background is not None
            self.assertEqual(background.attrib["fill"].lower(), "#ffffff")
            for text in svg.findall("s:text", NS):
                self.assertGreaterEqual(float(text.attrib["font-size"]), 20)
                self.assertNotEqual(text.text, figure["title"])
            for table in figure["source_tables"]:
                self.assertTrue(table.startswith("outputs/tables/"))
                self.assertTrue((ROOT / table).is_file())

    def test_matched_scatter_values_and_registry(self):
        self.assertEqual(len(self.figures), 2)
        pairs = self.figures[0]["data"]["matched_pairs"]
        self.assertEqual(len(pairs), 6)
        self.assertEqual([p['base_model_id']for p in pairs],[
            'gemma-4-31b-base','gemma-4-12b-base','qwen3.5-35b-a3b-base',
            'qwen3.5-4b-base','mistral-small-3.1-24b-base','llama-3.1-70b-base'])
        svg = ET.fromstring(self.figures[0]["svg"])
        # 108 data marks per shape, plus one corresponding legend mark.
        self.assertEqual(len(svg.findall("s:circle", NS)), 109)
        self.assertEqual(len(svg.findall("s:polygon", NS)), 109)
        self.assertEqual(sum(r.attrib.get("width") == "9"
                             for r in svg.findall("s:rect", NS)), 109)
        registry = {m["model_id"]: m for m in self.models}
        source = {(r["model_id"], r["condition"], r["pair_id"]): r
                  for r in self.results["open"]["bare_pairs"]}
        for pair in pairs:
            base, post = pair["base_model_id"], pair["post_model_id"]
            self.assertEqual(registry[base]["stage"], "base")
            self.assertEqual(registry[post]["stage"], "post")
            self.assertEqual(registry[base]["pair_group"], pair["pair_group"])
            self.assertEqual(registry[post]["pair_group"], pair["pair_group"])
            self.assertEqual(len(pair["points"]), 54)
            expected = {(c, p) for m, c, p in source if m == base}
            self.assertEqual({(p["condition"], p["pair_id"]) for p in pair["points"]}, expected)
            for point in pair["points"]:
                key = point["condition"], point["pair_id"]
                self.assertEqual(point["base_probability"], source[(base, *key)]["paired_probability_i"])
                self.assertEqual(point["post_probability"], source[(post, *key)]["paired_probability_i"])
            movement = self.results["open"]["checkpoint_movement"][pair["pair_group"]]
            self.assertEqual(pair["rmse"], movement["blocked_54_edges"]["rmse_probability"])
            self.assertEqual(pair["post_anonymous_geometry"], self.results["open"]["geometry"][post]["anonymous"])
        self.assertEqual({p["pair_group"] for p in pairs}, set(self.results["open"]["checkpoint_movement"]))

    def test_persona_and_sensitivity_keep_original_fields(self):
        self.assertEqual(len(self.figures), 2)
        data = self.figures[1]["data"]
        expected = [r for r in self.results["open"]["persona_summaries"] if r["condition"] == "anonymous"]
        self.assertEqual(len(data["persona_summaries"]), 60)
        key = lambda r: (r["model_id"], r["persona_id"])
        self.assertEqual(sorted(data["persona_summaries"], key=key), sorted(expected, key=key))
        self.assertEqual({r["model_id"] for r in expected}, {m["model_id"] for m in self.models if m["kind"] == "open"})
        sensitivity = [r for r in self.results["native_A3_excluded"]["persona_summaries"] if r["condition"] == "anonymous"]
        self.assertEqual(data["native_A3_excluded"]["persona_summaries"], sensitivity)
        self.assertTrue(all(r["n_pairs"] == 15 for r in sensitivity))
        self.assertEqual(len(data["model_order"]), 12)
        self.assertEqual(set(data["model_order"]), {r["model_id"] for r in expected})
        self.assertEqual(data['model_order'],[
            'gemma-4-31b-base','gemma-4-31b-instruct',
            'gemma-4-12b-base','gemma-4-12b-it',
            'qwen3.5-35b-a3b-base','qwen3.5-35b-a3b',
            'qwen3.5-4b-base','qwen3.5-4b',
            'mistral-small-3.1-24b-base','mistral-small-3.1-24b-instruct',
            'llama-3.1-70b-base','llama-3.1-70b-instruct'])
        for figure in self.figures:
            text=' '.join(t.text or ''for t in ET.fromstring(figure['svg']).findall('s:text',NS))
            self.assertNotIn('vLLM',text)
            self.assertNotIn('Transformers',text)
        self.assertEqual(len(data["displayed_sensitivity"]), 2)
        full = {key(r): r for r in expected}
        without = {key(r): r for r in sensitivity}
        registry = {m["model_id"]: m for m in self.models}
        for item in data["displayed_sensitivity"]:
            model_id = item["model_id"]
            self.assertEqual(registry[model_id]["stage"], "post")
            self.assertEqual(registry[model_id]["cohort"], "native-transformers")
            self.assertEqual(item["full"], full[model_id, "maker"])
            self.assertEqual(item["native_A3_excluded"], without[model_id, "maker"])
        self.assertIn("20 pp", self.figures[1]["svg"])
        self.assertIn("practical reference", self.figures[1]["caption"])


if __name__ == "__main__":
    unittest.main()
