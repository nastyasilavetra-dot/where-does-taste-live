"""Pure CPU metrics adapted from packet-94 code/nudge_analysis_lib.py.
Original formulas/thresholds retained; no private paths or execution harness.
Random-arm identities are an explicit argument instead of mutable module state.
"""
from collections import defaultdict
PROPERTIES = ('contrast', 'colour', 'space', 'transitions', 'marks')
BAR_PP = 3.0

def mean(xs):
    xs = list(xs)
    # Match the archived left-to-right binary64 additions explicitly: Python
    # 3.12+ changed built-in float sum, which can flip a near-zero sign flag.
    total = 0.0
    for value in xs:
        total += value
    return total / len(xs) if xs else float('nan')


def p_of(row, p_zero, item):
    """Probability that the model picks `item` in this row."""
    if item == row['candidate_zero_artwork_id']:
        return p_zero
    other = row['display_b_id'] if row['candidate_zero_artwork_id'] == row['display_a_id'] else row['display_a_id']
    if item != other:
        raise ValueError('Item not shown in row')
    return 1 - p_zero


def fit_table(proposal, rows, table):
    out = []
    for name, spec in proposal['nudges'].items():
        for target in spec['targets']:
            keys = [i['trial_id'] for i in spec['training'] if i['target_artwork_id'] == target]
            for arm in table:
                if all(k in table[arm] for k in keys):
                    ps = [p_of(rows[k], table[arm][k], target) for k in keys]
                    out.append(dict(nudge=name, target=target, arm=arm, configurations=len(ps),
                                    target_higher=sum(p > .5 for p in ps), mean_p_target_pct=100 * mean(ps)))
    return out


def pair_cells(rows, table, random_arms=()):
    pairs = defaultdict(lambda: defaultdict(list))
    meta = {}
    for key, row in rows.items():
        if row['bank'] != 'PAIRS':
            continue
        meta[row['pair_id']] = (row['property'], row['version'], row['carrier'])
        for arm, vals in table.items():
            if key in vals:
                p_zero = vals[key]
                pairs[row['pair_id']][arm].append(p_zero if row['candidate_zero_artwork_id'] == row['plus_item_id'] else 1 - p_zero)
    arms = [a for a in table if all(len(pairs[p][a]) == 6 for p in pairs)]
    cells = []
    for prop in PROPERTIES:
        for version in sorted({m[1] for m in meta.values() if m[0] == prop}):
            members = sorted(p for p, m in meta.items() if m[0] == prop and m[1] == version)
            cell: dict = dict(property=prop, version=version, carriers=[meta[p][2] for p in members],
                        clean_p_plus_pct=100 * mean(mean(pairs[p]['clean']) for p in members))
            for arm in arms:
                if arm == 'clean':
                    continue
                shifts = [100 * (mean(pairs[p][arm]) - mean(pairs[p]['clean'])) for p in members]
                same = all(s > 0 for s in shifts) or all(s < 0 for s in shifts)
                cell[arm] = dict(shift_pp=mean(shifts), by_carrier=dict(zip(cell['carriers'], shifts)), same_direction=same,
                                 clear=('plus' if mean(shifts) > 0 else 'minus') if same and abs(mean(shifts)) >= BAR_PP else 'none')
            cells.append(cell)
    largest_random = max((abs(c[a]['shift_pp']) for c in cells for a in random_arms if a in c), default=0.0)
    return cells, largest_random


def subject_splits(cells, control, nudges):
    """Packet 86: does the person picture (R) move differently from the other three, relative to the control?"""
    out = []
    for c in cells:
        if control not in c:
            continue
        ctrl = c[control]['by_carrier']
        for name in nudges:
            if name == control or name not in c:
                continue
            new = c[name]['by_carrier']
            gap = lambda d: d['R'] - mean(d[k] for k in 'JLQ')
            diff = {k: new[k] - ctrl[k] for k in 'JLRQ'}
            out.append(dict(property=c['property'], version=c['version'], nudge=name, control=control,
                            split_pp=gap(new) - gap(ctrl), mean_shift_minus_control_pp=c[name]['shift_pp'] - c[control]['shift_pp'],
                            by_carrier_minus_control=diff, all_four_lower=all(v < 0 for v in diff.values())))
    return out


def quartet_table(rows, table, prefs):
    out = []
    by_quartet = defaultdict(list)
    for key, row in rows.items():
        if row['bank'] != 'PAIRS':
            by_quartet[row['quartet']].append(row)
    for q in sorted(by_quartet):
        qrows = by_quartet[q]
        items = sorted({r['display_a_id'] for r in qrows} | {r['display_b_id'] for r in qrows})
        top = prefs[q]['top_tier']
        edges = [(a, b) for a in top for b in items if b not in top]
        for arm, vals in table.items():
            if not all(r['trial_id'] in vals for r in qrows):
                continue
            mp = {i: 100 * mean(p_of(r, vals[r['trial_id']], i) for r in qrows if i in (r['display_a_id'], r['display_b_id'])) for i in items}
            edge_p, stable = [], 0
            for a, b in edges:
                ps = [p_of(r, vals[r['trial_id']], a) for r in qrows if {a, b} == {r['display_a_id'], r['display_b_id']}]
                edge_p.append(100 * mean(ps))
                stable += all(p > .5 for p in ps)
            ranking = sorted(items, key=lambda i: -mp[i])
            out.append(dict(quartet=q, arm=arm, ranking=ranking, mean_pairwise_p_pct=mp, top_tier=top,
                            forced_first=prefs[q]['forced_first'], top_ranked_first=ranking[0] in top,
                            forced_first_ranked_first=ranking[0] == prefs[q]['forced_first'],
                            edges=len(edges), mean_p_preferred_pct=mean(edge_p), stable_agreeing_edges=stable))
    return out


def summary(quartets, arms, which):
    out = {}
    for arm in arms:
        sel = [x for x in quartets if x['arm'] == arm and x['quartet'] in which]
        if len(sel) != len(which):
            continue
        out[arm] = dict(quartets=len(sel), mean_p_preferred_pct=mean(x['mean_p_preferred_pct'] for x in sel),
                        top_ranked_first=sum(x['top_ranked_first'] for x in sel),
                        stable_agreeing_edges=sum(x['stable_agreeing_edges'] for x in sel), edges=sum(x['edges'] for x in sel))
    return out
