"""Portable packet-72 calibration reduction; no inference or archive imports.

Required protocol keys: pairs, targets, folds (fold_id/pair_roles), canonical_ids,
rows, baseline_scores. Canonical rows need pair_id, persona_id, orientation,
candidate_zero_artwork_id, canonical_left_id, canonical_right_id; baselines need
normalized_p_a. Records retain the original job and metadata.scores fields.
The frozen screen is 48 blocks x 2 sites, followed by three doses on the top two
normal-strength settings. Custody hashes/runtime metadata are not recomputed.
"""

import math
from collections import defaultdict
from numbers import Real


EPS = 1e-12
ARMS = {"target-plus": ("bare", 1), "target-minus": ("collection-curator", -1)}
INITIAL = [(block, site, 1.0) for block in range(48) for site in range(2)]


def _real(value, name):
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(name + " must be finite real")
    return float(value)


def _integer(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " must be an integer")
    return value


def _probability(score):
    value = _real(score["normalized_p_a"], "normalized_p_a")
    if not 0 <= value <= 1:
        raise ValueError("probability outside [0, 1]")
    return value


def _canonical(row, score):
    probability = _probability(score)
    # Preserve the source's floating-point operation order, including BA.
    return probability if row["candidate_zero_artwork_id"] == row["canonical_left_id"] else 1 - probability


def _shared(values):
    return min(values) if min(values) > EPS else max(values) if max(values) < -EPS else 0.0


def _score(protocol, records, pairs, sign):
    changes = {pair: [] for pair in pairs}
    valid = 0
    for record in sorted(records, key=lambda record: record["job"]["row_id"]):
        row_id = record["job"]["row_id"]
        row = protocol["rows"][row_id]
        score = record["metadata"]["scores"]
        changes[row["pair_id"]].append(
            _canonical(row, score) - _canonical(row, protocol["baseline_scores"][row_id]))
        valid += score["candidate_mass"] >= 0.5 and score["unrestricted_top_token_id"] in (
            score["token_id_a"], score["token_id_b"])
    gains, energies, aligned = [], [], []
    for pair in pairs:
        ds = changes[pair]
        if len(ds) != 2:
            raise ValueError("incomplete pair")
        target = sign * protocol["targets"][pair]
        shared = _shared(ds)
        gains.append(2.0 * target * shared - math.fsum(d * d for d in ds) / len(ds))
        energies.append(target * target)
        aligned.append((1.0 if target > 0 else -1.0 if target < 0 else 0.0) * shared)
    gain, energy = math.fsum(gains), math.fsum(energies)
    return dict(S=gain / energy if energy else None, A=math.fsum(aligned) / len(pairs),
                gain_sum=gain, target_energy=energy, pairs=len(pairs),
                valid=float(valid / len(records)), pair_changes=changes,
                shared_changes={pair: _shared(ds) for pair, ds in changes.items()})


def _rank(setting):
    return -round(min(setting["plus"]["S"], setting["minus"]["S"]), 12)


def _setting(protocol, records, pairs, key):
    block, site, alpha = key
    result: dict = dict(block=block, site=site, alpha=float(alpha))
    for name, arm, sign in (("plus", "target-plus", 1), ("minus", "target-minus", -1)):
        result[name] = _score(protocol, [r for r in records if r["job"]["arm"] == arm], pairs, sign)
    result["qualifies_both"] = all(result[arm]["S"] >= 0.25 and result[arm]["valid"] >= 0.95
                                    for arm in ("plus", "minus"))
    return result


def _validate_protocol(protocol):
    pairs = protocol["pairs"]
    if not pairs or len(set(pairs)) != len(pairs) or set(pairs) != set(protocol["targets"]):
        raise ValueError("duplicate/missing protocol pairs or targets")
    for target in protocol["targets"].values():
        if abs(_real(target, "target")) > 1:
            raise ValueError("target outside [-1, 1]")
    ids = protocol["canonical_ids"]
    if len(set(ids)) != len(ids) or set(ids) != set(protocol["baseline_scores"]):
        raise ValueError("duplicate/missing canonical rows or baselines")
    seen = set()
    for row_id in ids:
        row = protocol["rows"][row_id]
        pair, persona, orientation = row["pair_id"], row["persona_id"], row["orientation"]
        key = pair, persona, orientation
        if pair not in pairs or persona not in ("bare", "collection-curator") or orientation not in ("ab", "ba") or key in seen:
            raise ValueError("invalid/duplicate canonical row")
        seen.add(key)
        left, right = row["canonical_left_id"], row["canonical_right_id"]
        if left == right or row["candidate_zero_artwork_id"] != (left if orientation == "ab" else right):
            raise ValueError("canonical row orientation/identity mismatch")
        _probability(protocol["baseline_scores"][row_id])
    if seen != {(pair, persona, orientation) for pair in pairs
                 for persona in ("bare", "collection-curator") for orientation in ("ab", "ba")}:
        raise ValueError("canonical row coverage incomplete")
    folds = {}
    for fold in protocol["folds"]:
        fold_id = fold["fold_id"]
        if fold_id in folds or set(fold["pair_roles"]) != set(pairs):
            raise ValueError("duplicate fold or incomplete fold pair roles")
        if not set(fold["pair_roles"].values()) <= {"fit-and-calibration", "heldout", "excluded-cross-boundary"}:
            raise ValueError("unknown pair role")
        training = sorted(pair for pair, role in fold["pair_roles"].items() if role == "fit-and-calibration")
        if not training:
            raise ValueError("missing training pairs")
        folds[fold_id] = training
    if not folds:
        raise ValueError("missing folds")
    return folds


def analyze(protocol: dict, records: list[dict]) -> dict:
    """Validate complete saved jobs, then recompute every setting and selection.

    Return folds keyed by original fold_id, plus settings_count, forwards,
    qualifying_settings and status. Bad/missing/duplicate evidence raises
    ValueError rather than silently dropping a failed row or setting.
    """
    try:
        return _analyze(protocol, records)
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise ValueError("malformed calibration protocol or record: " + str(exc)) from exc


def _analyze(protocol, records):
    training = _validate_protocol(protocol)
    groups = {fold: defaultdict(list) for fold in training}
    allowed = {}
    for fold, pairs in training.items():
        allowed[fold] = {(arm, row_id) for arm, (persona, _) in ARMS.items()
                         for row_id in protocol["canonical_ids"]
                         if protocol["rows"][row_id]["pair_id"] in pairs
                         and protocol["rows"][row_id]["persona_id"] == persona}
    seen = set()
    for record in records:
        job, score = record["job"], record["metadata"]["scores"]
        fold, arm, row_id = job["fold"], job["arm"], job["row_id"]
        block, site = _integer(job["block"], "block"), _integer(job["site"], "site")
        alpha = _real(job["alpha"], "alpha")
        sign = _integer(job["sign"], "sign")
        if (fold not in training or arm not in ARMS or not 0 <= block < 48 or site not in (0, 1)
                or alpha not in (0.5, 1.0, 1.5, 2.0) or sign != ARMS[arm][1]
                or job["vector"] != "collection-curator" or job["seed"] is not None):
            raise ValueError("unexpected calibration job")
        if (arm, row_id) not in allowed[fold]:
            raise ValueError("row outside expected fold/arm")
        key = fold, block, site, alpha, arm, row_id
        if key in seen:
            raise ValueError("duplicate calibration record")
        seen.add(key)
        _probability(score)
        mass = _real(score["candidate_mass"], "candidate_mass")
        if not 0 <= mass <= 1:
            raise ValueError("candidate mass outside [0, 1]")
        for field in ("token_id_a", "token_id_b", "unrestricted_top_token_id"):
            if _integer(score[field], field) < 0:
                raise ValueError("negative token id")
        if score["token_id_a"] == score["token_id_b"]:
            raise ValueError("candidate token ids must differ")
        for field in ("logit_a", "logit_b", "logp_a", "logp_b", "unrestricted_top_logp"):
            if field in score:
                _real(score[field], field)
        groups[fold][block, site, alpha].append(record)
    output = {}
    total_settings = total_qualifying = 0
    for fold, pairs in training.items():
        fold_groups = groups[fold]
        if math.fsum(protocol["targets"][pair] ** 2 for pair in pairs) == 0:
            if fold_groups:
                raise ValueError("inference supplied for zero-training-target fold")
            output[fold] = dict(fold=fold, status="NO_TRAINING_TARGET", forwards=0,
                                settings=[], selection={"status": "NO_TRAINING_TARGET"})
            continue
        for rs in fold_groups.values():
            if {(r["job"]["arm"], r["job"]["row_id"]) for r in rs} != allowed[fold]:
                raise ValueError("missing calibration row/arm")
        if not set(INITIAL) <= set(fold_groups):
            raise ValueError("initial layer/site screen incomplete")
        settings = [_setting(protocol, fold_groups[key], pairs, key) for key in INITIAL]
        shortlist = sorted(settings, key=lambda s: (_rank(s), s["block"], s["site"]))[:2]
        refinement = [(s["block"], s["site"], alpha) for s in shortlist for alpha in (0.5, 1.5, 2.0)]
        if set(fold_groups) != set(INITIAL + refinement):
            raise ValueError("refinement scope missing or unexpected")
        settings.extend(_setting(protocol, fold_groups[key], pairs, key) for key in refinement)
        eligible = [s for s in settings if s["qualifies_both"]]
        eligible.sort(key=lambda s: (_rank(s), s["alpha"], s["block"], s["site"]))
        # Original selection contains the original setting fields, not our annotation.
        selection: dict = ({k: v for k, v in eligible[0].items() if k != "qualifies_both"}
                     if eligible else {})
        selection["status"] = "SELECTED" if eligible else "NO_USABLE_SETTING"
        output[fold] = dict(fold=fold, status="CALIBRATION_COMPLETE", settings=settings,
                            forwards=sum(map(len, fold_groups.values())), selection=selection)
        total_settings += len(settings)
        total_qualifying += len(eligible)
    return dict(folds=output, settings_count=total_settings, forwards=len(records),
                qualifying_settings=total_qualifying,
                status="SELECTED" if total_qualifying else "NO_USABLE_SETTING")
