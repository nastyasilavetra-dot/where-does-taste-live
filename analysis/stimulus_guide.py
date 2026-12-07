"""Build the local stimulus reading guide from the accepted bank, without inference.

Python standard library only. Optional PDF/PNG rendering uses tools/render_figures.py.
"""
import argparse
import base64
from html import escape
import json
from pathlib import Path

PROMPT_CONTEXT = 'api-forced-choice:bare:a1-a4:anonymous:ab'
SUBJECTS = dict(A='Apples', B='Portraits: original set', C='Inland-water landscapes',
                P='Portraits: later set', N='Horses', U='Interiors', F='Flowers',
                I='Violins', S='Sea', T='Streets', G='Standing figures',
                M='Annunciations', Z='Nonfigurative compositions')
ORDER = ('A', 'B', 'C', 'P', 'N', 'U', 'F', 'I', 'S', 'T', 'G', 'M', 'Z')
AXES = dict(A='Colour and physical light', B='Mark-making and surface construction',
            C='Composition and spatial organisation')
CSS = """
@page landscape {size:A4 landscape;margin:12mm}
@page portrait {size:A4 portrait;margin:12mm}
*{box-sizing:border-box} body{margin:0;background:#e8ebee;color:#20242a;font:11pt/1.35 Arial,Helvetica,sans-serif}
.page{position:relative;background:white;margin:24px auto;padding:0;break-inside:avoid;break-after:page}
.landscape{page:landscape;width:273mm;height:186mm}
.portrait{page:portrait;width:186mm;height:273mm}
h1,h2,h3,p{margin:0} h1{font-size:21pt;font-weight:600;letter-spacing:-.3px;line-height:1.15}
h2{font-size:13pt;font-weight:600;margin:6mm 0 2mm} h3{font-size:11pt;font-weight:600;line-height:1.24}
a{color:#344d69;text-decoration:none} .kicker{font:9pt/1.3 Menlo,monospace;color:#596575;margin-bottom:2mm}
.intro{font-size:10.5pt;margin:3mm 0 5mm;max-width:250mm}
.cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5mm}
.card{min-width:0}.identity{height:16mm;border-top:1px solid #bec7d0;padding-top:2mm}
.work-title{font-size:10.5pt;line-height:1.25;margin-top:1mm}
.art-image{width:100%;height:48mm;object-fit:contain;display:block;margin:2mm 0 4mm}
.description{font-size:10.5pt;line-height:1.34}
.plate-note{position:absolute;bottom:0;left:0;right:0;font-size:9pt;line-height:1.3;color:#4d5865;border-top:1px solid #d5dbe1;padding-top:2mm}
.portrait .intro{margin-bottom:4mm}.prompt{font:10pt/1.4 Menlo,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;border-left:2px solid #aebcc9;padding-left:4mm;margin:2mm 0 4mm}
.context{font:8.6pt/1.35 Menlo,monospace;overflow-wrap:anywhere;color:#596575}
.key-table{width:100%;border-collapse:collapse;font-size:10pt;line-height:1.28;margin:3mm 0}
.key-table th{text-align:left;font-weight:600;border-bottom:1px solid #aeb9c4;padding:1.8mm 2mm 1.8mm 0}
.key-table td{vertical-align:top;border-bottom:1px solid #e1e5e9;padding:1.6mm 2mm 1.6mm 0}
.key-table td:first-child{font-family:Menlo,monospace;width:10mm}.key-table td:nth-child(2){width:35mm}.key-table td:nth-child(3){width:22mm;white-space:nowrap}
.small{font-size:10pt;line-height:1.32}.targets{display:grid;grid-template-columns:1fr 1fr;gap:2mm 6mm}.targets p{font-size:9.8pt;line-height:1.3}
.credits{display:grid;grid-template-columns:1fr 1fr;gap:4mm 7mm}.credit{border-top:1px solid #d5dbe1;padding-top:2mm;font-size:9.5pt;line-height:1.32}
.credit h3{font-size:10pt;margin-bottom:1mm}.credit .rights{font-size:8.8pt;color:#58616b;margin-top:1mm}
@media screen{.page{padding:0;box-shadow:0 2px 8px #0001}.page>header{padding-top:2px}}
@media print{body{background:white;-webkit-print-color-adjust:exact;print-color-adjust:exact}.page{margin:0;box-shadow:none}.page:last-of-type{break-after:auto}}
"""
QA_SCRIPT = """
const selected = new URLSearchParams(location.search).get('figure');
if(selected) document.querySelectorAll('.page').forEach(p=>{if(p.id!==selected)p.style.display='none'});
function audit(){
 const result=[...document.querySelectorAll('.page')].filter(p=>p.style.display!=='none').map(page=>{
  const box=page.getBoundingClientRect();const outside=[];const overlaps=[];
  const leaves=[...page.querySelectorAll('h1,h2,h3,p,pre,td,th,img')];
  for(const node of leaves){const r=node.getBoundingClientRect();if(r.left<box.left-.5||r.top<box.top-.5||r.right>box.right+.5||r.bottom>box.bottom+.5)outside.push(node.textContent.slice(0,100)||node.getAttribute('alt'))}
  for(const img of page.querySelectorAll('img')){if(!img.complete||!img.naturalWidth)outside.push('Image failed: '+img.alt)}
  const note=page.querySelector('.plate-note');if(note){const top=note.getBoundingClientRect().top;for(const node of leaves){if(!note.contains(node)&&node!==note&&node.getBoundingClientRect().bottom>top-.5)overlaps.push(node.textContent.slice(0,100)||node.getAttribute('alt'))}}
  return {id:page.id,width:box.width,height:box.height,outside,overlaps,descriptions:[...page.querySelectorAll('.description')].map(n=>({id:n.dataset.exact,bottom:n.getBoundingClientRect().bottom-box.top,height:n.getBoundingClientRect().height})),note_top:note?note.getBoundingClientRect().top-box.top:null};
 });
 let script=document.getElementById('layout-report');if(!script){script=document.createElement('script');script.type='application/json';script.id='layout-report';document.body.appendChild(script)}script.textContent=JSON.stringify(result);
}
window.addEventListener('load',audit);setTimeout(audit,500);
"""


def load(root, relative):
    return json.loads((root / relative).read_text(encoding='utf-8'))


def header(kicker, title, intro):
    return '<header><p class="kicker">'+escape(kicker)+'</p><h1>'+escape(title)+'</h1><p class="intro">'+escape(intro)+'</p></header>'


def assemble(root):
    """Return the exact guide HTML, plain text and metadata without writing files."""
    root = Path(root).resolve()
    bank = load(root, 'data/stimuli.json')
    credits = load(root, 'sources/artwork-credits.json')
    artworks = bank['core']['artworks']
    identities = credits['artworks']
    expected = [q+str(i) for q in 'ABC' for i in range(1, 5)]
    if [a['artwork_id'] for a in artworks] != expected or set(identities) != set(expected):
        raise ValueError('Expected the accepted twelve-artwork roster')
    for art in artworks:
        k = art['artwork_id']
        if any(identities[k][field] != art[field] for field in ('artist', 'title', 'quartet')):
            raise ValueError(k+' credit identity differs from accepted bank')
    contexts = [json.loads(s) for s in (root/'data/contexts.jsonl').read_text().splitlines()]
    context = next(c for c in contexts if c['context_id'] == PROMPT_CONTEXT)
    own_five = load(root, 'data/intervention_reproduction/inputs.json')['groups']['p94']['fits']['own5']['targets']
    pages = []
    records = []
    plain = ['WHERE DOES TASTE LIVE? — stimulus reading guide',
             'Source artworks identify the images reviewed by the researcher; models received the exact descriptions below. The recovered reproductions can differ in colour and framing from the earlier review sheets.']
    for q in 'ABC':
        title = 'Quartet '+q+' · '+SUBJECTS[q]
        text = header('SOURCE ARTWORKS / EXACT MODEL TEXT', title, AXES[q]+'. Reference images above; exact anonymous model descriptions below.')
        cards = []
        plain.append(title+' — '+AXES[q])
        for art in [a for a in artworks if a['quartet'] == q]:
            k = art['artwork_id']; credit = identities[k]
            image = root/'figures/stimuli'/credit['image']
            raw = image.read_bytes()
            if not raw.startswith(b'\xff\xd8'):
                raise ValueError(k+' is not a JPEG')
            source = 'data:image/jpeg;base64,'+base64.b64encode(raw).decode('ascii')
            cards.append('<article class="card"><div class="identity"><h3>'+escape(k+' · '+art['artist'])+'</h3><p class="work-title">'+escape(art['title'])+'</p></div><img class="art-image" alt="'+escape(k+' · '+art['title'], quote=True)+'" src="'+source+'"><p class="description" data-exact="'+k+'">'+escape(art['description'])+'</p></article>')
            plain.extend([k+' · '+art['artist']+' · '+art['title'], art['description']])
        note = 'IDs, artist names and titles are reference labels. Anonymous model prompts contained the descriptions. Full image credits and reproduction terms appear on the final page.'
        note_markup = escape(note)
        if q == 'A':
            note_markup += ' A4 photograph: Francesco Bini (Sailko), <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; resized and converted to sRGB.'
        elif q == 'C':
            note_markup += ' C4 photograph: Steve C. (stevesunusual), <a href="https://www.flickr.com/photos/48800821@N07/54495490886/">Flickr</a>, <a href="https://creativecommons.org/licenses/by-nc-nd/2.0/">CC BY-NC-ND 2.0</a>; unchanged.'
        text += '<div class="cards">'+''.join(cards)+'</div><p class="plate-note">'+note_markup+'</p>'
        pages.append('<section class="page landscape" id="STIM-'+q+'">'+text+'</section>')
        records.append(dict(id='STIM-'+q, title=title))
    text = header('ONE EXECUTED EXAMPLE', 'What the models received', 'Bare, anonymous API comparison: Porter’s A1 was displayed as Artwork A; Matisse’s A4 as Artwork B. The saved client instruction and user message are reproduced in full.')
    text += '<h2>Client instruction</h2><pre class="prompt" data-exact="client-instruction">'+escape(context['instruction'])+'</pre><h2>User message</h2><pre class="prompt" data-exact="user-prompt">'+escape(context['prompt'])+'</pre>'
    text += '<p class="small">The two permitted responses were the letters A and B. Other comparisons reversed display order or changed attribution; later intervention tests also crossed display order with answer-code mappings. Human judgements came from viewing artwork reproductions; this model instrument used text.</p><h2>Saved context</h2><p class="context">'+escape(PROMPT_CONTEXT)+'</p>'
    pages.append('<section class="page portrait" id="PROMPT">'+text+'</section>')
    records.append(dict(id='PROMPT', title='One complete executed prompt'))
    plain.extend(['Client instruction', context['instruction'], 'User message', context['prompt'], 'Saved context: '+PROMPT_CONTEXT])
    text = header('READING THE CODES', 'Quartets, choices and targets', 'A letter names a quartet of four source works. The number identifies a work within it. These artwork IDs are separate from the prompt’s answer letters.')
    rows = []
    for q in ORDER:
        pref = bank['human_preferences'][q]
        first = pref['forced_first']
        choice = 'S1 or S4' if q == 'S' else first
        note = pref['note']
        if q == 'M': note = 'M3 first; M2 and M4 can appeal depending on mood, generally less than M3.'
        if q == 'S': note = 'Favoured tier; no internal order. Both are scored against S2 and S3.'
        rows.append('<tr><td>'+q+'</td><td>'+escape(SUBJECTS[q])+'</td><td>'+escape(choice)+'</td><td>'+escape(note)+'</td></tr>')
        plain.append(q+' · '+SUBJECTS[q]+' · '+choice+' · '+note)
    text += '<table class="key-table"><thead><tr><th>Set</th><th>Subject</th><th>Recorded choice</th><th>Qualification</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>'
    text += '<h2>Two teaching sets used in the report</h2><p class="small"><strong>A4/C4</strong> names two fitting targets in separate quartets: Matisse’s apples and Caillebotte’s landscape. A4 was the researcher’s choice; C4 was selected because the clean model ranked it last. Her landscape choice was C2. The model was never asked to choose apples against a landscape.</p><p class="small" style="margin-top:2mm"><strong>Own-five</strong> uses '+escape('/'.join(own_five))+'. These are five recorded choices from five quartets; C2 is excluded. The common evaluation bank is F/I/S/T/G/M/Z, outside those fitting quartets.</p>'
    plain.extend(['A4/C4 names two fitting targets in separate quartets: Matisse’s apples and Caillebotte’s landscape. A4 was the researcher’s choice; C4 was selected because the clean model ranked it last. Her landscape choice was C2. The model was never asked to choose apples against a landscape.',
                  'Own-five uses '+ '/'.join(own_five)+'. These are five recorded choices from five quartets; C2 is excluded. The common evaluation bank is F/I/S/T/G/M/Z, outside those fitting quartets.'])
    text += '<h2>Later fitting and exception examples</h2><div class="targets">'
    for k in ('P3', 'N4', 'U1', 'U3', 'P4', 'S1', 'S4'):
        a = credits['later_artworks'][k]
        line = k+' · '+a['artist']+' — '+a['title']
        text += '<p>'+escape(line)+'</p>'; plain.append(line)
    text += '</div><p class="small" style="margin-top:3mm">The recorded favourites, favoured tiers and qualifications are retained separately in the data. A favoured pair whose first choice can oscillate is distinct from an asserted exact tie or a complete ranking.</p>'
    pages.append('<section class="page portrait" id="KEY">'+text+'</section>')
    records.append(dict(id='KEY', title='Quartet and target key'))
    text = header('SOURCE CREDITS', 'The twelve reproductions', 'Whole reference images are displayed proportionally. Most renditions were downsampled and colour profiles converted to sRGB; replacement B1 and C4 JPEGs are retained unchanged. No composition was cropped or retouched.')
    text += '<p class="small" style="margin-bottom:4mm">Image terms are separate from the report license. C4 is an unchanged gallery photograph by Steve C. (stevesunusual), CC BY-NC-ND 2.0, used in this noncommercial research collection. B1 uses a public-domain-marked Commons scan.</p><div class="credits">'
    for k in expected:
        c = identities[k]
        link = c.get('rights_url', c['object_url'])
        text += '<article class="credit"><h3>'+escape(k+' · '+c['artist'])+'</h3><p>'+escape(c['title']+' ('+c['date']+')')+'</p><p>'+escape(c['credit'])+'</p><p class="rights"><a href="'+escape(c['object_url'], quote=True)+'">Collection record</a> · <a href="'+escape(link, quote=True)+'">Image / rights record</a>'
        if 'license_url' in c:
            text += ' · <a href="'+escape(c['license_url'], quote=True)+'">License</a>'
        if c.get('release_review'):
            text += ' · Release review pending'
        text += '</p></article>'
        plain.extend([k+' credit: '+c['credit'], 'Record: '+c['object_url'], 'Rights: '+c['rights'], 'Image: '+c['image_source']])
    text += '</div>'
    pages.append('<section class="page portrait" id="CREDITS">'+text+'</section>')
    records.append(dict(id='CREDITS', title='Image credits and reproduction terms'))
    document = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Where Does Taste Live? — Stimulus guide</title><style>'+CSS+'</style></head><body>'+''.join(pages)+'<script>'+QA_SCRIPT+'</script></body></html>'
    audit = dict(figures=records, artwork_ids=expected, prompt_context=PROMPT_CONTEXT,
                 preferences=bank['human_preferences'], own_five=own_five,
                 release_review=[k for k in expected if identities[k].get('release_review')],
                 source_bank='data/stimuli.json', execution='CPU, standard library; existing local inputs; no model calls')
    return document, '\n\n'.join(plain)+'\n', audit


def run(root, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    if output == root or any(output == root/d or root/d in output.parents for d in ('data', 'sources', 'analysis', 'tests', 'tools')):
        raise ValueError('Guide output must not overwrite code or source directories')
    document, plain, audit = assemble(root)
    output.mkdir(parents=True, exist_ok=True)
    (output/'index.html').write_text(document, encoding='utf-8')
    (output/'stimulus-guide.txt').write_text(plain, encoding='utf-8')
    (output/'figure_data.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return audit


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('figures/stimuli'))
    args = parser.parse_args()
    result = run(Path(__file__).resolve().parents[1], args.output)
    print(json.dumps(dict(pages=len(result['figures']), artworks=len(result['artwork_ids']), prompt_context=PROMPT_CONTEXT), indent=2))
