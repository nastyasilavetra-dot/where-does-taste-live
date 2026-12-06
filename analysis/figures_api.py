"""Two white-background API figures; all measurements come from supplied results."""
from math import ceil

from .figure_draw import Canvas, INK, SECONDARY, GRID, BLUE, GRAY, WHITE, linear


# Presentation order, not a performance ranking. Metadata validates cohort membership.
ROSTER = (
    ('claude-opus-4.6', 'Opus 4.6', 'Op'),
    ('claude-sonnet-4.5', 'Sonnet 4.5', 'So'),
    ('gemini-3.1-pro-preview', 'Gemini 3.1 Pro', 'GP'),
    ('gemini-3.7-flash', 'Gemini 3.7 Flash', 'GF'),
    ('gpt-5.6-sol', 'Sol', 'Sol'),
    ('gpt-5.6-luna', 'Luna', 'Lun'),
    ('deepseek-v4.1-flash-1017', 'DeepSeek', 'DS'),
    ('mistral-large-4-0', 'Mistral Large', 'ML'),
)
ROLES = ('attentive-viewer', 'maker', 'caretaker', 'collection-curator',
         'art-history-professor')
ROLE_LABELS = (('Attentive', 'framing'), ('Maker',), ('Care-', 'taker'), ('Curator',),
               ('Art hist.', 'prof.'))
ARTWORKS = tuple(group + str(i) for group in 'ABC' for i in range(1, 5))


def _matrix(rows, ids, columns, column_key, value_key):
    index = {(r['system_id'], r[column_key]): r for r in rows}
    return [[100 * index[model, column][value_key] for column in columns]
            for model in ids]


def _headers(canvas, x, width, labels):
    for i, lines in enumerate(labels):
        canvas.multiline(x + (i + .5) * width, 109, lines, size=20,
                         anchor='middle', line_height=24)


def _heatmap(canvas, matrix, x, y, cw, rh, maximum, outlines=False):
    for i, values in enumerate(matrix):
        for j, value in enumerate(values):
            canvas.heat_cell(x + j * cw, y + i * rh, cw, rh, value,
                             maximum, outline=outlines and value >= 20, size=20)


def _f3(api, ids):
    similarity = [r for r in api['bare_similarities']
                  if r['condition'] == 'anonymous' and r['profile'] == 'bare'
                  and r['system_a'] in ids and r['system_b'] in ids]
    distances = [[0.0] * len(ids) for _ in ids]
    if len(similarity) != 28:
        raise ValueError('F3 requires all 28 anonymous API model pairs')
    for row in similarity:
        i, j = ids.index(row['system_a']), ids.index(row['system_b'])
        distances[i][j] = distances[j][i] = row['mad'] * 100
    rows = [r for r in api['artwork_win_counts']
            if r['condition'] == 'anonymous' and r['profile'] == 'bare'
            and r['system_id'] in ids]
    index = {(r['system_id'], r['artwork']): r for r in rows}
    trials = {r['trials'] for r in rows}
    if len(trials) != 1:
        raise ValueError('F3 expects equal comparison counts per artwork')
    trial_count = next(iter(trials))
    c4_counts = sorted({r['wins'] for r in rows if r['artwork'] == 'C4'})
    rates = [[index[model, artwork]['wins'] / index[model, artwork]['trials'] * 100
              for artwork in ARTWORKS] for model in ids]
    c = Canvas(1440, 780, 'API baseline distances and within-quartet choices')
    c.panel(28, 42, 'A', 'Bare pair-profile distance')
    c.panel(744, 42, 'B', 'Within-quartet choice profiles')
    c.text(230, 78, 'Anonymous labels · 18 aligned pairs', size=20, fill=SECONDARY)
    c.text(744, 78, 'Anonymous · same rows as A · wins / trials (%)', size=20, fill=SECONDARY)
    for i, (_, label, tag) in enumerate(ROSTER):
        c.text(214, 193 + i * 54, label, size=21, anchor='end')
        c.text(230 + (i + .5) * 58, 143, tag, size=20, anchor='middle')
    for group, label in enumerate(('A · apples', 'B · portraits', 'C · landscapes')):
        center = 744 + (group * 4 + 2) * 55
        c.text(center, 110, label, size=20, anchor='middle', fill=SECONDARY)
        c.line(744 + group * 220 + 4, 119, 744 + (group + 1) * 220 - 4, 119)
    for j, artwork in enumerate(ARTWORKS):
        c.text(744 + (j + .5) * 55, 143, artwork, size=20, anchor='middle')
    _heatmap(c, distances, 230, 160, 58, 54, 25)
    _heatmap(c, rates, 744, 160, 55, 54, 100)
    c.colorbar(230, 659, 320, 25, 'Mean absolute distance (pp)')
    c.colorbar(744, 659, 350, 100, 'Within-quartet win rate (%)')
    c.text(230, 736, 'Column keys follow the full row roster.', size=20, fill=SECONDARY)
    c.text(744, 736, f'{trial_count} comparisons / item; within-quartet scores.', size=20, fill=SECONDARY)
    return {
        'id': 'F3', 'title': 'API baseline distances and within-quartet choices',
        'svg': c.finish(),
        'caption': ('Bare, anonymous API profiles are compared by mean absolute distance '
                    'over 18 artwork-aligned, order-balanced pair probabilities (pp). '
                    'The symmetric matrix has zero diagonal and a fixed 0–25 pp scale. '
                    f'Adjacent win rates use {trial_count} comparisons per artwork within its own '
                    f'quartet. C4 bare win counts are {", ".join(map(str, c4_counts))} across all models.'),
        'source_tables': ['outputs/tables/api_bare_similarity.csv',
                          'outputs/tables/api_artwork_wins.csv'],
        'data': {'model_ids': ids[:], 'distance_matrix_pp': distances,
                 'artwork_ids': list(ARTWORKS), 'artwork_rows': rows,
                 'artwork_win_rates_pct': rates},
    }


def _f4(api, ids):
    persona = [r for r in api['persona_summaries']
               if r['condition'] == 'anonymous' and r['system_id'] in ids]
    order = [r for r in api['orientation_diagnostics']
             if r['condition'] == 'anonymous' and r['system_id'] in ids]
    c4 = [r for r in api['artwork_win_counts']
          if r['condition'] == 'anonymous' and r['artwork'] == 'C4'
          and r['profile'] in ('bare', 'maker') and r['system_id'] in ids]
    attribution = [r for r in api['attribution_movement']
                   if r['profile_id'] == 'bare' and r['condition_zero'] == 'anonymous'
                   and r['condition_one'] in ('correct', 'permuted') and r['system_id'] in ids]
    effects = _matrix(persona, ids, ROLES, 'persona_id', 'mad_c_minus_b')
    gaps = _matrix(order, ids, ('bare',) + ROLES, 'profile', 'mean_order_gap')
    magnitude_max = max(10, ceil(max(v for row in effects + gaps for v in row) / 10) * 10)
    c = Canvas(1440, 850, 'API persona, order and artist-label sensitivity')
    c.panel(28, 36, 'A', 'Persona movement')
    c.panel(810, 36, 'B', 'Presentation-order gap')
    c.text(230, 72, 'Anonymous · role − bare MAD (pp)', size=20, fill=SECONDARY)
    c.text(810, 72, 'Same rows as A · mean |AB − BA| (pp)', size=20, fill=SECONDARY)
    _headers(c, 230, 90, ROLE_LABELS)
    _headers(c, 810, 96, (('Bare',),) + ROLE_LABELS)
    for i, (_, label, tag) in enumerate(ROSTER):
        c.text(214, 175 + i * 36, tag + '  ' + label, size=20, anchor='end')
    _heatmap(c, effects, 230, 150, 90, 36, magnitude_max, outlines=True)
    _heatmap(c, gaps, 810, 150, 96, 36, magnitude_max)
    c.colorbar(230, 478, 350, magnitude_max, 'Persona MAD (pp)')
    c.colorbar(810, 478, 350, magnitude_max, 'Mean absolute order gap (pp)')
    c.text(230, 540, 'Outline: MAD ≥ 20 pp (0.20 probability); original practical reference.',
           size=20, fill=SECONDARY)
    c.panel(28, 582, 'C', 'C4 under the Maker persona')
    c.panel(810, 582, 'D', 'Bare artist-label movement')
    bare = {r['system_id']: r for r in c4 if r['profile'] == 'bare'}
    maker = {r['system_id']: r for r in c4 if r['profile'] == 'maker'}
    trials = {r['trials'] for r in c4}
    if len(trials) != 1:
        raise ValueError('F4 expects equal C4 trial counts')
    trial_count = next(iter(trials))
    bare_counts = sorted({r['wins'] for r in bare.values()})
    c.text(230, 612, f'Maker picks / {trial_count}; bare reference = ' + ', '.join(map(str, bare_counts)),
           size=20, fill=SECONDARY)
    # Shape plus monochrome shading distinguishes the two label contrasts.
    c.circle(817, 607, 5, fill=BLUE)
    c.text(831, 614, 'Correct − anon.', size=20, fill=SECONDARY)
    c.rect(1036, 602, 10, 10, fill=WHITE, stroke=INK)
    c.text(1058, 614, 'Permuted − anon. (MAD pp)', size=20, fill=SECONDARY)
    plot_y, plot_h = 631, 160
    for value in (0, trial_count / 2, trial_count):
        y = linear(value, 0, trial_count, plot_y + plot_h, plot_y)
        c.line(230, y, 678, y)
        c.text(217, y + 7, '%g' % value, size=20, anchor='end', fill=SECONDARY)
    for i, model in enumerate(ids):
        x = 230 + (i + .5) * 56
        count = maker[model]['wins']
        y = linear(count, 0, trial_count, plot_y + plot_h, plot_y)
        c.rect(x - 13, y, 26, plot_y + plot_h - y, fill=BLUE)
        inside = count >= trial_count * .9
        c.text(x, y + 25 if inside else y - 9, str(count), size=20,
               anchor='middle', fill=WHITE if inside else INK)
        by = linear(bare[model]['wins'], 0, trial_count, plot_y + plot_h, plot_y)
        c.line(x - 19, by, x + 19, by, stroke=INK, width=2)
        c.text(x, 827, ROSTER[i][2], size=20, anchor='middle')
    attr_max = max(10, ceil(max(r['mad_condition_movement'] * 100 for r in attribution) / 10) * 10)
    for value in (0, attr_max / 2, attr_max):
        y = linear(value, 0, attr_max, plot_y + plot_h, plot_y)
        c.line(810, y, 1386, y)
        c.text(797, y + 7, '%g' % value, size=20, anchor='end', fill=SECONDARY)
    attr_index = {(r['system_id'], r['condition_one']): r for r in attribution}
    for i, model in enumerate(ids):
        x = 810 + (i + .5) * 72
        points = []
        for condition, offset in (('correct', -10), ('permuted', 10)):
            value = attr_index[model, condition]['mad_condition_movement'] * 100
            points.append((x + offset, linear(value, 0, attr_max, plot_y + plot_h, plot_y)))
        c.line(*points[0], *points[1], stroke=GRAY)
        c.circle(*points[0], r=6, fill=BLUE)
        c.rect(points[1][0] - 5, points[1][1] - 5, 10, 10, fill=WHITE, stroke=INK)
        c.text(x, 827, ROSTER[i][2], size=20, anchor='middle')
    return {
        'id': 'F4', 'title': 'API persona, order and artist-label sensitivity',
        'svg': c.finish(),
        'caption': ('A shows each persona’s mean absolute probability change from bare; '
                    'B shows the mean absolute gap between the two display orders, AB and BA. '
                    'Both upper panels use order-aligned artwork probabilities, the same respondent '
                    'roster and a shared magnitude scale. Outlines mark the original practical '
                    '20 pp reference. C counts C4 landscape wins under Maker against the bare '
                    'reference. D shows mean absolute changes from anonymous labels to correct '
                    'and permuted artist labels under bare prompts.'),
        'source_tables': ['outputs/tables/api_persona.csv', 'outputs/tables/api_orientation.csv',
                          'outputs/tables/api_artwork_wins.csv', 'outputs/tables/api_attribution.csv'],
        'data': {'model_ids': ids[:], 'role_ids': list(ROLES), 'persona_rows': persona,
                 'order_rows': order, 'c4_rows': c4, 'attribution_rows': attribution,
                 'persona_matrix_pp': effects, 'order_matrix_pp': gaps},
    }


def build(results, models):
    """Return F3 and F4 artifacts without reading files or mutating the inputs."""
    ids = [row[0] for row in ROSTER]
    available = {m['model_id'] for m in models if m.get('kind') == 'api'}
    missing = set(ids) - available
    if missing:
        raise ValueError('Missing API model metadata: ' + ', '.join(sorted(missing)))
    return [_f3(results['api'], ids), _f4(results['api'], ids)]
