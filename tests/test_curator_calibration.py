"""Synthetic, inference-free tests for packet-72 calibration reduction."""
import copy
import unittest

from analysis.curator_calibration import analyze


def fixture(plus=0.125, minus=-0.125):
    protocol = {
        "pairs": ["p", "zero"], "targets": {"p": 0.25, "zero": 0.0},
        "canonical_ids": [], "rows": {}, "baseline_scores": {},
        "folds": [
            {"fold_id": "fold-1", "pair_roles": {"p": "fit-and-calibration", "zero": "heldout"}},
            {"fold_id": "fold-6", "pair_roles": {"p": "heldout", "zero": "fit-and-calibration"}},
        ],
    }
    for pair in protocol["pairs"]:
        for persona in ("bare", "collection-curator"):
            for orientation in ("ab", "ba"):
                row_id = pair + "-" + persona + "-" + orientation
                protocol["canonical_ids"].append(row_id)
                protocol["rows"][row_id] = dict(
                    pair_id=pair, persona_id=persona, orientation=orientation,
                    canonical_left_id="L", canonical_right_id="R",
                    candidate_zero_artwork_id="L" if orientation == "ab" else "R")
                protocol["baseline_scores"][row_id] = {"normalized_p_a": 0.5}
    settings = [(b, s, 1.0) for b in range(48) for s in range(2)]
    settings += [(0, s, a) for s in range(2) for a in (0.5, 1.5, 2.0)]
    records = []
    for block, site, alpha in settings:
        for arm, persona, sign, delta in (
            ("target-plus", "bare", 1, plus),
            ("target-minus", "collection-curator", -1, minus),
        ):
            for orientation in ("ab", "ba"):
                records.append({"job": dict(
                    fold="fold-1", block=block, site=site, alpha=alpha,
                    arm=arm, row_id="p-" + persona + "-" + orientation,
                    sign=sign, vector="collection-curator", seed=None),
                    "metadata": {"scores": dict(
                        normalized_p_a=0.5 + (delta if orientation == "ab" else -delta),
                        candidate_mass=0.5, token_id_a=1, token_id_b=2,
                        unrestricted_top_token_id=1)}})
    return protocol, records


class CuratorCalibrationTests(unittest.TestCase):
    def test_metrics_and_joint_gate(self):
        protocol, records = fixture()
        result = analyze(protocol, records)
        self.assertEqual(result["settings_count"], 102)
        self.assertEqual(result["forwards"], 408)
        self.assertEqual(result["qualifying_settings"], 102)
        self.assertEqual(result["status"], "SELECTED")
        setting = result["folds"]["fold-1"]["settings"][0]
        for arm, delta in (("plus", 0.125), ("minus", -0.125)):
            outcome = setting[arm]
            self.assertEqual(outcome["S"], 0.75)
            self.assertEqual(outcome["A"], 0.125)
            self.assertEqual(outcome["gain_sum"], 0.046875)
            self.assertEqual(outcome["target_energy"], 0.0625)
            self.assertEqual(outcome["valid"], 1.0)
            self.assertEqual(outcome["pair_changes"], {"p": [delta, delta]})
            self.assertEqual(outcome["shared_changes"], {"p": delta})
        self.assertTrue(setting["qualifies_both"])
        selected = result["folds"]["fold-1"]["selection"]
        self.assertEqual((selected["block"], selected["site"], selected["alpha"]), (0, 0, 0.5))
        self.assertEqual(result["folds"]["fold-6"]["status"], "NO_TRAINING_TARGET")
        self.assertEqual(result["folds"]["fold-6"]["settings"], [])

    def test_subtraction_and_validity_are_joint_requirements(self):
        protocol, records = fixture(minus=0.125)
        result = analyze(protocol, records)
        self.assertEqual(result["status"], "NO_USABLE_SETTING")
        self.assertEqual(result["qualifying_settings"], 0)
        self.assertEqual(result["settings_count"], 102)
        protocol, records = fixture()
        for record in records:
            if record["job"]["arm"] == "target-minus":
                record["metadata"]["scores"]["unrestricted_top_token_id"] = 3
        result = analyze(protocol, records)
        self.assertEqual(result["qualifying_settings"], 0)
        self.assertEqual(result["folds"]["fold-1"]["settings"][0]["minus"]["valid"], 0.0)
        for record in records:
            record["metadata"]["scores"]["unrestricted_top_token_id"] = 1
            record["metadata"]["scores"]["candidate_mass"] = 0.499
        self.assertEqual(analyze(protocol, records)["qualifying_settings"], 0)

    def test_order_and_opposed_changes(self):
        protocol, records = fixture(plus=0.0, minus=0.0)
        for record in records:
            # Same raw movement on AB and BA is opposite canonical movement.
            record["metadata"]["scores"]["normalized_p_a"] = 0.625
        result = analyze(protocol, records)
        plus = result["folds"]["fold-1"]["settings"][0]["plus"]
        self.assertEqual(plus["pair_changes"], {"p": [0.125, -0.125]})
        self.assertEqual(plus["shared_changes"], {"p": 0.0})
        self.assertEqual(plus["S"], -0.25)
        self.assertEqual(analyze(protocol, list(reversed(records))), result)

    def test_duplicate_missing_and_unexpected_records(self):
        protocol, records = fixture()
        variants = [records + [records[0]], records[1:], records[4:], records[:-4]]
        wrong = copy.deepcopy(records)
        wrong[0]["job"]["sign"] = -1
        variants.append(wrong)
        wrong = copy.deepcopy(records)
        wrong[0]["job"]["row_id"] = "zero-bare-ab"
        variants.append(wrong)
        wrong = copy.deepcopy(records)
        wrong[0]["job"]["fold"] = "fold-6"
        variants.append(wrong)
        wrong = copy.deepcopy(records)
        wrong[-1]["job"]["block"] = 47
        variants.append(wrong)
        for variant in variants:
            with self.subTest(job=variant[0]["job"], count=len(variant)):
                with self.assertRaises(ValueError):
                    analyze(protocol, variant)

    def test_nonfinite_and_bad_protocol(self):
        protocol, records = fixture()
        for field in ("normalized_p_a", "candidate_mass", "token_id_a"):
            for bad in (float("nan"), float("inf"), True):
                wrong = copy.deepcopy(records)
                wrong[0]["metadata"]["scores"][field] = bad
                with self.subTest(field=field, bad=bad):
                    with self.assertRaises(ValueError):
                        analyze(protocol, wrong)
        for change in ("fold", "canonical", "baseline", "target"):
            wrong = copy.deepcopy(protocol)
            if change == "fold":
                wrong["folds"].append(wrong["folds"][0])
            elif change == "canonical":
                wrong["canonical_ids"].pop()
            elif change == "baseline":
                wrong["baseline_scores"].pop("p-bare-ab")
            else:
                wrong["targets"]["p"] = float("nan")
            with self.subTest(change=change):
                with self.assertRaises(ValueError):
                    analyze(wrong, records)


if __name__ == "__main__":
    unittest.main()
