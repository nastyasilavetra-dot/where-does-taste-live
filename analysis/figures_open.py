"""White-background SVGs for matched open checkpoints; no I/O or inference."""
from .figure_draw import Canvas, INK, SECONDARY, GRID, BLUE, GRAY, WHITE, linear

ROLES = (
    ('attentive-viewer', 'Attentive'), ('maker', 'Maker'),
    ('caretaker', 'Caretaker'), ('collection-curator', 'Curator'),
    ('art-history-professor', 'Professor'),
)
CONDITIONS = ('anonymous', 'correct', 'permuted')
FAMILY_ORDER = ('gemma-4-31b','gemma-4-12b','qwen3.5-35b-a3b',
                'qwen3.5-4b','mistral-small-3.1-24b','llama-3.1-70b')


def _family_order(groups):
    """Display order only; preserve cohort metadata and original estimands."""
    rank={name:i for i,name in enumerate(FAMILY_ORDER)}
    if {p['pair_group'].split(':')[0]for p in groups}!=set(rank):
        raise ValueError('Unexpected open family roster')
    return sorted(groups,key=lambda p:rank[p['pair_group'].split(':')[0]])


def _label(model):
    """Keep family, version and nominal size, including the MoE size suffix."""
    return model['pair_group'].split(':')[0].replace('mistral-small-', 'Mistral ').replace(
        'llama-', 'Llama ').replace('qwen', 'Qwen ').replace('gemma-', 'Gemma ').replace(
        '-a3b', '-A3B').replace('-70b', ' 70B').replace('-35b', ' 35B').replace(
        '-24b', ' 24B').replace('-31b', ' 31B').replace('-12b', ' 12B').replace('-4b', ' 4B')


def _marker(canvas, condition, x, y):
    if condition == 'anonymous':
        canvas.circle(x, y, 4.5, fill=BLUE, stroke=WHITE, sw=.7)
    elif condition == 'correct':
        canvas.rect(x-4.5, y-4.5, 9, 9, fill=WHITE, stroke=BLUE, sw=1.7)
    else:
        canvas.polygon([(x, y-5.5), (x-5, y+4), (x+5, y+4)], fill=GRAY, stroke=WHITE, sw=.7)


def _matched(results, registry):
    source = {(r['model_id'], r['condition'], r['pair_id']): r
              for r in results['open']['bare_pairs']}
    groups = []
    for group, movement in results['open']['checkpoint_movement'].items():
        base, post = movement['base_model_id'], movement['post_model_id']
        if (registry[base]['stage'], registry[post]['stage']) != ('base', 'post'):
            raise ValueError('Expected registered base/post checkpoints')
        if registry[base]['pair_group'] != group or registry[post]['pair_group'] != group:
            raise ValueError('Checkpoint pair group mismatch')
        points = []
        for condition in CONDITIONS:
            base_ids = {p for m, c, p in source if m == base and c == condition}
            post_ids = {p for m, c, p in source if m == post and c == condition}
            if base_ids != post_ids or len(base_ids) != 18:
                raise ValueError('Expected 18 identically matched artwork pairs per condition')
            for pair_id in sorted(base_ids):
                points.append({'condition': condition, 'pair_id': pair_id,
                               'base_probability': source[base, condition, pair_id]['paired_probability_i'],
                               'post_probability': source[post, condition, pair_id]['paired_probability_i']})
        groups.append({'pair_group': group, 'base_model_id': base, 'post_model_id': post,
                       'cohort': registry[base]['cohort'], 'points': points,
                       'rmse': movement['blocked_54_edges']['rmse_probability'],
                       'post_anonymous_geometry': dict(results['open']['geometry'][post]['anonymous'])})
    # Keep instrument provenance in data; it does not dictate display order.
    historical = sorted((p for p in groups if p['cohort'] == 'historical-vllm'),
                        key=lambda p: p['pair_group'])
    native = sorted((p for p in groups if p['cohort'] == 'native-transformers'),
                    key=lambda p: p['pair_group'])
    if len(historical) != 4 or len(native) != 2:
        raise ValueError('Expected four historical and two native matched groups')
    return historical, native


def _scatter(results, registry, historical, native):
    title = 'Matched base and post-trained open-checkpoint content profiles'
    canvas = Canvas(1440, 850, title)
    groups=_family_order(historical+native)
    for condition, x in zip(CONDITIONS, (405, 620, 805)):
        _marker(canvas, condition, x, 66)
        canvas.text(x+15, 73, condition.capitalize(), size=20, fill=SECONDARY)
    canvas.text(25, 460, 'Post content probability (%)', anchor='middle', rotate=-90)
    layout = [(groups[0],90,104),(groups[1],90,493),
              (groups[2],550,104),(groups[3],550,493),
              (groups[4],1040,104),(groups[5],1040,493)]
    for pair, x, top in layout:
        geo = pair['post_anonymous_geometry']
        canvas.text(x, top, _label(registry[pair['base_model_id']]), weight='bold')
        canvas.text(x, top+24, f"Paired RMSE: {100*pair['rmse']:.1f} pp", size=20)
        canvas.text(x, top+48, f"Post anon: consistent {geo['hard_order_consistent']}/18", size=20, fill=SECONDARY)
        canvas.text(x, top+72, f"Median order gap: {100*geo['median_orientation_probability_gap']:.1f} pp", size=20, fill=SECONDARY)
        y, width, height = top+92, 330, 190
        for value in (0, .5, 1):
            px = linear(value, 0, 1, x, x+width)
            py = linear(value, 0, 1, y+height, y)
            canvas.line(px, y, px, y+height)
            canvas.line(x, py, x+width, py)
        canvas.line(x, y+height, x+width, y, stroke=GRAY, width=1.5, dash='5 5')
        canvas.haxis(x, y+height, width, 0, 1, (0, .5, 1),
                     'Base content probability (%)', formatter=lambda v: str(round(v*100)))
        canvas.vaxis(x, y, height, 0, 1, (0, .5, 1), formatter=lambda v: str(round(v*100)))
        for point in pair['points']:
            _marker(canvas, point['condition'],
                    linear(point['base_probability'], 0, 1, x, x+width),
                    linear(point['post_probability'], 0, 1, y+height, y))
    caption = (
        'Each panel compares base and post-trained content probabilities for 54 matched cells: '
        '18 artwork pairs under three attribution conditions. Each dot tracks the same artwork '
        'within its pair on both axes; the dashed equality line marks identical probabilities. '
        'Content probability is sigmoid((ABmargin−BAmargin)/2). Paired RMSE summarises base/post '
        'probability differences in percentage points. The adjacent diagnostics give the '
        'post-trained anonymous stable-pair count and median absolute reversal gap.'
    )
    return {'id': 'F2', 'title': title, 'svg': canvas.finish(), 'caption': caption,
            'source_tables': ['outputs/tables/open_bare_pairs.csv',
                              'outputs/tables/open_checkpoint_movement.csv',
                              'outputs/tables/open_geometry.csv'],
            'data': {'matched_pairs': [p for p, _, _ in layout]}}


def _personas(results, registry, historical, native):
    title = 'Anonymous open-checkpoint persona effects and order sensitivity'
    rows = [r.copy() for r in results['open']['persona_summaries'] if r['condition'] == 'anonymous']
    lookup = {(r['model_id'], r['persona_id']): r for r in rows}
    sensitivity = [r.copy() for r in results['native_A3_excluded']['persona_summaries']
                   if r['condition'] == 'anonymous']
    excluded = {(r['model_id'], r['persona_id']): r for r in sensitivity}
    order = [p[stage] for p in _family_order(historical+native) for stage in ('base_model_id', 'post_model_id')]
    canvas = Canvas(1440, 850, title)
    # Two independent open-only estimands use the same explicit 0–100 pp display range.
    left, right, cell_width = 400, 922, 96
    canvas.text(left+240, 33, 'Persona MAD vs bare', weight='bold', anchor='middle')
    canvas.text(right+240, 33, 'Persona order gap', weight='bold', anchor='middle')
    canvas.text(left+240, 64, 'Arithmetic AB/BA profiles · pp', size=20, anchor='middle', fill=SECONDARY)
    canvas.text(right+240, 64, 'Canonical AB vs BA · pp', size=20, anchor='middle', fill=SECONDARY)
    canvas.text(24, 105, 'Checkpoint · stage', size=20, fill=SECONDARY)
    for index, (_, label) in enumerate(ROLES):
        for start in (left, right):
            canvas.text(start+(index+.5)*cell_width, 105, label, size=20, anchor='middle')
    for index, model_id in enumerate(order):
        model = registry[model_id]
        y = 148+index*32+sum(10 for boundary in (4,8,10)if index>=boundary)
        if index in (4,8,10):canvas.line(24,y-6,1400,y-6,stroke=GRID)
        canvas.text(24, y+23, _label(model)+' · '+model['stage'], size=20)
        for column, (role, _) in enumerate(ROLES):
            row = lookup[model_id, role]
            canvas.heat_cell(left+column*cell_width, y, cell_width, 32,
                             row['mad_c_minus_b']*100, max_value=100,
                             outline=row['mad_c_minus_b'] >= .20)
            canvas.heat_cell(right+column*cell_width, y, cell_width, 32,
                             row['persona_order_mad']*100, max_value=100)
    canvas.colorbar(left, 620, 300, 100, 'MAD (pp)')
    canvas.colorbar(right, 620, 300, 100, 'Order gap (pp)')
    canvas.text(24, 705, '12B Gemma / 4B Qwen post · Maker MAD sensitivity (pp)', weight='bold')
    canvas.text(720, 705, 'Full 18 pairs → A3-excluded 15 pairs', size=20, fill=SECONDARY)
    displayed = []
    for index, pair in enumerate(native):
        model_id = pair['post_model_id']
        full, without = lookup[model_id, 'maker'], excluded[model_id, 'maker']
        canvas.text(24, 746+index*35, _label(registry[model_id])+' · post')
        canvas.text(720, 746+index*35,
                    f"{100*full['mad_c_minus_b']:.1f} → {100*without['mad_c_minus_b']:.1f}")
        displayed.append({'model_id': model_id, 'full': full.copy(), 'native_A3_excluded': without.copy()})
    canvas.text(24, 830, 'Outlined MAD cells ≥20 pp: original practical reference.', size=20, fill=SECONDARY)
    caption = (
        'Anonymous persona profiles for all 12 checkpoints, grouped by family with adjacent '
        'base/post rows. Left: mean absolute change from bare in arithmetic artwork-aligned '
        'AB/BA probabilities across 18 pairs. Right: mean absolute AB–BA probability gap under '
        'each persona. Units are percentage points (pp). Outlines mark the original 20 pp '
        'practical reference. The bottom section compares Maker MAD over all 18 pairs with '
        'the 15 pairs excluding A3 for post-trained Gemma 12B and Qwen 4B.'
    )
    return {'id': 'S1', 'title': title, 'svg': canvas.finish(), 'caption': caption,
            'source_tables': ['outputs/tables/open_persona.csv',
                              'outputs/tables/native_A3_excluded_persona.csv'],
            'data': {'persona_summaries': rows,
                     'native_A3_excluded': {'persona_summaries': sensitivity},
                     'displayed_sensitivity': displayed, 'model_order': order,
                     'persona_order': [role for role, _ in ROLES],
                     'units': 'percentage points', 'practical_reference': .20}}


def build(results, models):
    """Return exactly F2 and S1, retaining unrounded source data in each payload."""
    registry = {m['model_id']: m for m in models if m['kind'] == 'open'}
    historical, native = _matched(results, registry)
    return [_scatter(results, registry, historical, native),
            _personas(results, registry, historical, native)]
