"""Build the integrated reading edition and its matching figure gallery.

Optional document tools: markdown-it-py and beautifulsoup4; existing local Chrome.
Numerical analysis and SVG export remain standard-library-only. No model calls.
Run from the repository root after figure export: python3 tools/render_report.py
"""
import argparse
import base64
import functools
import http.server
from html import escape
import json
from pathlib import Path
import re
from runpy import run_path
import subprocess
import tempfile
import threading

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

STIMULUS_PLATES = {'figures/stimuli/previews/stim-'+q.lower()+'.png':'STIM-'+q for q in 'ABC'}

CSS = """
@page {size:A4; margin:18mm 19mm 20mm;
 @bottom-left {content:'Where Does Taste Live?';font:8pt Arial;color:#777}
 @bottom-right {content:counter(page);font:8pt Arial;color:#777}}
@page plate {size:A4 landscape; margin:9mm 10mm 15mm;
 @bottom-left {content:'Where Does Taste Live? · Figures';font:8pt Arial;color:#777}
 @bottom-right {content:counter(page);font:8pt Arial;color:#777}}
@page stimulus {size:A4 landscape;margin:12mm;
 @bottom-left {content:'Where Does Taste Live? · Stimuli';font:8pt Arial;color:#777}
 @bottom-right {content:counter(page);font:8pt Arial;color:#777}}
@page materials {size:A4 portrait;margin:12mm;
 @bottom-left {content:'Where Does Taste Live? · Materials';font:8pt Arial;color:#777}
 @bottom-right {content:counter(page);font:8pt Arial;color:#777}}
*{box-sizing:border-box} html{background:#fff;color:#20242a}
body{font-family:Arial,Helvetica,sans-serif;font-size:11.2pt;line-height:1.42;margin:0}
main{max-width:1120px;margin:40px auto;padding:0 36px}
h1,h2,h3{font-weight:600;line-height:1.19;break-after:avoid}
h1{font-size:30pt;letter-spacing:-.7px;margin:0 0 15px}
h2{font-size:19pt;letter-spacing:-.25px;margin:28px 0 14px}
h3{font-size:13.6pt;margin:18px 0 9px}
p{margin:0 0 6px;orphans:3;widows:3;overflow-wrap:anywhere}
a{color:#344d69;text-decoration:none} code{font:9.1pt Menlo,monospace}
strong{font-weight:600} ul{padding-left:22px;margin:8px 0 16px} li{margin:4px 0}
hr{border:0;border-top:1px solid #d5d9de;margin:30px 0}
.subtitle{font-size:16pt;font-weight:400;color:#505761;line-height:1.35;margin:0 0 12px}
.toc{margin:22px 0 26px;padding:15px 0 12px;border-top:1px solid #d5d9de;border-bottom:1px solid #d5d9de;break-inside:avoid}
.toc p{font-size:10pt;font-weight:600;margin:0 0 7px}.toc a{display:block;font-size:10pt;line-height:1.55}
.toc .extras{margin-top:8px;font-weight:400}.toc .extras a{display:inline}
.plate{page:plate;break-before:page;break-after:page;break-inside:avoid;margin:30px 0;padding:0}
.plate img,.plate svg{width:100%;height:auto;max-height:160mm;display:block;object-fit:contain;object-position:center}
.plate[data-source="figures/f5.svg"] img,.plate[data-source="figures/f6.svg"] img,
.plate[data-source="figures/f5.svg"] svg,.plate[data-source="figures/f6.svg"] svg{max-height:150mm}
figcaption{font-size:10pt;line-height:1.36;margin-top:7mm;color:#303740;overflow-wrap:anywhere}
.appendix-title,.bibliography-title{break-before:page;margin-top:0}
.reference{font-size:10pt;line-height:1.32;margin-bottom:6px;padding-left:4mm;text-indent:-4mm;break-inside:avoid}
.bibliography{column-count:2;column-gap:8mm;column-fill:balance}.keep-together{break-inside:avoid}
.compact-text p{line-height:1.34;margin-bottom:4px}.compact-text h3{margin:12px 0 8px}
.compact-text>h2:first-child,.compact-text>h3:first-child{margin-top:0}
.stimulus-page,.materials-page{position:relative;background:white;margin:24px auto;padding:0;break-before:page;break-after:page;break-inside:avoid}
.stimulus-page{page:stimulus;width:273mm;height:186mm}
.materials-page{page:materials;width:186mm;height:273mm}
.stimulus-page p,.materials-page p{margin:0}
.stimulus-page h2,.materials-page h2{font-size:21pt;line-height:1.15;margin:0;font-weight:600}
.stimulus-page h3,.materials-page h3{font-size:11pt;line-height:1.24;margin:0;font-weight:600}
.kicker{font:9pt/1.3 Menlo,monospace;color:#596575;margin-bottom:2mm!important}
.intro{font-size:10.5pt;line-height:1.35;margin:3mm 0 5mm!important}
.cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5mm}
.card{min-width:0}.identity{height:16mm;border-top:1px solid #bec7d0;padding-top:2mm}
.work-title{font-size:10.5pt;line-height:1.25;margin-top:1mm!important}
.art-image{width:100%;height:48mm;object-fit:contain;display:block;margin:2mm 0 4mm}
.description{font-size:10.5pt;line-height:1.34}
.plate-note{position:absolute;bottom:0;left:0;right:0;font-size:9pt;line-height:1.3;color:#4d5865;border-top:1px solid #d5dbe1;padding-top:2mm}
.materials-page>h2{font-size:13pt;margin:6mm 0 2mm}.materials-page .intro{margin-bottom:4mm!important}
.prompt{font:10pt/1.4 Menlo,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;border-left:2px solid #aebcc9;padding-left:4mm;margin:2mm 0 4mm}
.context{font:8.6pt/1.35 Menlo,monospace;overflow-wrap:anywhere;color:#596575}
.key-table{width:100%;border-collapse:collapse;font-size:10pt;line-height:1.28;margin:3mm 0}
.key-table th{text-align:left;font-weight:600;border-bottom:1px solid #aeb9c4;padding:1.8mm 2mm 1.8mm 0}
.key-table td{vertical-align:top;border-bottom:1px solid #e1e5e9;padding:1.6mm 2mm 1.6mm 0}
.key-table td:first-child{font-family:Menlo,monospace;width:10mm}.key-table td:nth-child(2){width:35mm}.key-table td:nth-child(3){width:22mm;white-space:nowrap}
.small{font-size:10pt;line-height:1.32}.targets{display:grid;grid-template-columns:1fr 1fr;gap:2mm 6mm}.targets p{font-size:9.8pt;line-height:1.3}
.credits{display:grid;grid-template-columns:1fr 1fr;gap:4mm 7mm}.credit{border-top:1px solid #d5dbe1;padding-top:2mm;font-size:9.5pt;line-height:1.32}
.credit h3{font-size:10pt;margin-bottom:1mm}.credit .rights{font-size:8.8pt;color:#58616b;margin-top:1mm!important}
[hidden]{display:none!important}.single .gallery-nav{display:none}
.gallery-nav{padding:10px 0 24px;font-size:11pt}.gallery-nav a{margin-right:15px}
@media print{main{max-width:none;margin:0;padding:0}.plate,.stimulus-page,.materials-page{margin:0}
 #section-1{break-before:page;margin-top:0}.toc{margin-bottom:0}.gallery-nav{display:none}
 a{color:inherit}body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""

GALLERY_QA = """
(async()=>{await document.fonts.ready;
 const only=new URLSearchParams(location.search).get('figure');
 if(only){document.body.classList.add('single');document.querySelectorAll('.gallery-item').forEach(p=>p.hidden=p.id!==only)}
 const result=[];
 for(const page of document.querySelectorAll('.gallery-item')){
  if(page.hidden)continue;const svg=page.querySelector('svg'),box=(svg||page).getBoundingClientRect();
  const nodes=[...page.querySelectorAll(svg?'svg text':'h2,h3,p,pre,td,th,img')];const outside=[],overlaps=[];
  for(const n of nodes){const r=n.getBoundingClientRect();if(r.left<box.left-.5||r.top<box.top-.5||r.right>box.right+.5||r.bottom>box.bottom+.5)outside.push(n.textContent.slice(0,100)||n.alt)}
  if(svg){for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++){const a=nodes[i].getBoundingClientRect(),b=nodes[j].getBoundingClientRect();if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>3)overlaps.push([nodes[i].textContent,nodes[j].textContent])}}
  else{const note=page.querySelector('.plate-note');if(note){const top=note.getBoundingClientRect().top;for(const n of nodes)if(!note.contains(n)&&n!==note&&n.getBoundingClientRect().bottom>top-.5)overlaps.push(n.textContent.slice(0,100)||n.alt)}}
  for(const i of page.querySelectorAll('img'))if(!i.complete||!i.naturalWidth)outside.push('Image failed: '+i.alt);
  result.push({id:page.id,height:Math.ceil(page.getBoundingClientRect().height),outside,overlaps});
 }
 const script=document.createElement('script');script.id='layout-report';script.type='application/json';script.textContent=JSON.stringify(result);document.body.appendChild(script);
})();
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def guide_sections(root):
    assemble = run_path(str(Path(__file__).resolve().parents[1]/'analysis/stimulus_guide.py'))['assemble']
    document, _, _ = assemble(root)
    guide = BeautifulSoup(document, 'html.parser')
    result = {}
    for node in guide.select('section.page'):
        ident = node['id']
        node['class'] = ['stimulus-page' if ident.startswith('STIM-') else 'materials-page']
        title = node.find('h1'); title.name = 'h2'
        if ident.startswith('STIM-'):
            title.string = title.get_text().replace('Quartet ', 'Stimulus plate ', 1)
        else:
            title.string = {'PROMPT':'Appendix B1. One complete prompt', 'KEY':'Appendix B2. Quartets, choices and targets', 'CREDITS':'Appendix B3. Image credits'}[ident]
        result[ident] = node
    return result


def reading_gallery(root, body):
    payload = json.loads((root/'figures/figure_data.json').read_text())
    pages, records = [], []
    for node in body.select('.stimulus-page,figure.plate'):
        page = BeautifulSoup(str(node), 'html.parser').find()
        if 'stimulus-page' in page.get('class', []):
            ident = page['id']; title = page.find('h2').get_text(); caption = page.select_one('.intro').get_text()
            source = 'stimuli/index.html#'+ident
            note=page.select_one('.plate-note')
            for text_node in list(note.find_all(string=True)):
                updated=str(text_node).replace('Full image credits and reproduction terms appear on the final page.','Full credits: report.pdf, Appendix B3.')
                if updated!=str(text_node):text_node.replace_with(updated)
        else:
            caption = page.figcaption.get_text()
            match = re.match(r'Figure ([1-7])', caption)
            if match is None:raise ValueError('Missing report figure number in gallery')
            ident = 'FIG-'+match.group(1)
            title = caption.split('. ', 2)[1]; source = page['data-source'].removeprefix('figures/')
            svg = base64.b64decode(page.img['src'].split(',',1)[1]).decode('utf-8')
            page.img.replace_with(BeautifulSoup(svg, 'html.parser').svg)
            page['id'] = ident
        page['class'] = page.get('class', [])+['gallery-item']
        pages.append(str(page)); records.append(dict(id=ident,title=title,caption=caption,source=source))
    supporting = next(r for r in payload['figures'] if r['id']=='S1')
    svg = (root/'figures'/supporting['filename']).read_text()
    caption = 'Supporting figure S1. '+supporting['caption']
    pages.append('<figure class="plate gallery-item" id="S1">'+svg+'<figcaption>'+escape(caption)+'</figcaption></figure>')
    records.append(dict(id='S1',title=supporting['title'],caption=caption,source=supporting['filename']))
    nav='<nav class="gallery-nav"><h1>Where Does Taste Live? · Reading figures</h1><p>Three stimulus plates, the seven report figures in reading order, and supporting persona figure S1.</p>'+''.join('<a href="#'+r['id']+'">'+r['id']+'</a>'for r in records)+'</nav>'
    document='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Where Does Taste Live? — reading figures</title><style>'+CSS+'</style></head><body><main>'+nav+''.join(pages)+'</main><script>'+GALLERY_QA+'</script></body></html>'
    (root/'figures/index.html').write_text(document)
    payload['reading_figures'] = records
    payload['reading_verification'] = dict(status='ASSEMBLED',figures=[r['id']for r in records],source='report.md + accepted stimulus bank',archival_only=['F1','F2','S2'],note='Original SVG exports and unrounded plotted values remain in figures; the reading gallery selects the report presentation.')
    (root/'figures/figure_data.json').write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')
    captions=['# Where Does Taste Live? — reading figure captions','', 'Current reading order; original plot metadata and historical alternatives remain in `figure_data.json` and the SVG exports.','']
    for r in records:
        captions += ['## '+r['id']+' · '+r['title'],'',r['caption'],'','Source: `'+r['source']+'`','']
    (root/'figures/captions.md').write_text('\n'.join(captions))
    return records


def publication_page(root, document):
    """Publish the same article with responsive layout and repository-local assets."""
    page = BeautifulSoup(document, 'html.parser')
    repo = 'https://github.com/nastyasilavetra-dot/where-does-taste-live'
    canonical = 'https://nastyasilavetra-dot.github.io/where-does-taste-live/'
    authors = page.select_one('main > p em').get_text().split(' · ', 1)[0]
    for name, content in [('viewport', 'width=device-width, initial-scale=1'),
                          ('author', authors),
                          ('description', 'Aesthetic preferences in language models and the problem of making judgement teachable. Report, data and reproducible analysis.')]:
        page.head.append(page.new_tag('meta', attrs={'name':name, 'content':content}))
    page.head.append(page.new_tag('link', rel='canonical', href=canonical))
    style = page.new_tag('style', id='public-screen')
    style.string = """
@media screen {
 body{font-size:17px;line-height:1.6}
 main{max-width:1120px;padding:0 28px;margin:32px auto 64px}
 p{margin-bottom:14px}h2,h3{scroll-margin-top:24px}
 a{text-decoration:underline;text-underline-offset:3px}a:hover{color:#152f4c}
 .publication-links,.publication-footer{max-width:1120px;margin:auto;padding:18px 28px;font-size:14px;line-height:1.6}
 .publication-links{display:flex;flex-wrap:wrap;gap:12px 24px;border-bottom:1px solid #d5d9de}
 .publication-footer{border-top:1px solid #d5d9de;margin-bottom:32px;color:#505761}
 .plate{margin:40px 0}.plate img{max-height:none!important;height:auto;width:100%}
 figcaption{font-size:15px;line-height:1.55;margin-top:14px}
 .stimulus-page,.materials-page{width:100%;height:auto;margin:40px 0}
 .plate-note{position:static;margin-top:24px!important;padding-top:12px}
 .cards{gap:20px}.identity{height:auto;min-height:76px;padding-top:10px}
 .art-image{height:200px;margin:16px 0}.description{font-size:15px;line-height:1.55}
 .bibliography{column-count:1}.reference{font-size:15px;line-height:1.55}
 .key-table{display:block;max-width:100%;overflow-x:auto}
 .prompt{font-size:14px;line-height:1.6}.context{font-size:13px}
 .credits{gap:24px}.credit{font-size:15px;line-height:1.55}.credit .rights{font-size:13px}
 .toc a{font-size:15px;line-height:1.8}.toc p{font-size:15px}
 .small,.targets p{font-size:15px;line-height:1.55}
}
@media screen and (max-width:760px){
 .cards{grid-template-columns:repeat(2,minmax(0,1fr))}
 main{padding:0 20px}h1{font-size:34px}.subtitle{font-size:21px}
 .publication-links,.publication-footer{padding:16px 20px}
}
@media screen and (max-width:480px){
 .cards,.credits,.targets{grid-template-columns:1fr}
 .identity{min-height:0}.art-image{height:260px}.description{font-size:16px}
 .stimulus-page h2{font-size:26px}.plate-note{font-size:14px}
}
@media print{.publication-links,.publication-footer{display:none}}
"""
    page.head.append(style)
    credits = json.loads((root/'sources/artwork-credits.json').read_text())['artworks']
    for image in page.find_all('img'):
        figure = image.find_parent('figure', class_='plate')
        if figure is not None:
            source = figure['data-source']
            image['alt'] = figure.figcaption.get_text().split('. ', 2)[1]
        else:
            ident = image['alt'].split(' · ', 1)[0]
            source = 'figures/stimuli/'+credits[ident]['image']
        if base64.b64decode(image['src'].split(',',1)[1]) != (root/source).read_bytes():
            raise ValueError('Public image differs from the report: '+source)
        image['src'] = source
        image['loading'] = 'lazy'; image['decoding'] = 'async'
        link = page.new_tag('a', href=source, target='_blank', rel='noopener')
        image.wrap(link)
    nav = page.new_tag('nav', attrs={'class':'publication-links', 'aria-label':'Report resources'})
    for href, label in [('report.pdf', 'Download PDF'), (repo, 'GitHub · data & code'),
                        ('report.txt', 'Plain text'), ('#CREDITS', 'Artwork credits')]:
        link = page.new_tag('a', href=href); link.string=label; nav.append(link)
    page.main.insert_before(nav)
    footer = page.new_tag('footer', attrs={'class':'publication-footer'})
    footer.append(authors+' · Report text and original research data: ')
    link = page.new_tag('a', href='https://creativecommons.org/licenses/by/4.0/');link.string='CC BY 4.0';footer.append(link)
    footer.append('. Code: ')
    link = page.new_tag('a', href=repo+'/blob/main/LICENSE');link.string='MIT';footer.append(link)
    footer.append('. Third-party artworks retain their individual terms; see the image credits. Click any image to open its full-size source.')
    page.main.insert_after(footer)
    (root/'index.html').write_text(str(page))
    (root/'.nojekyll').write_text('')


def build(root) -> dict:
    root = Path(root).resolve()
    md = MarkdownIt('commonmark', {'html': False})
    report = BeautifulSoup(md.render((root/'report.md').read_text()), 'html.parser')
    chapters = []
    for heading in report.find_all('h2'):
        match = re.match(r'^([1-7])\. ', heading.get_text())
        if match:
            heading['id'] = 'section-'+match.group(1); heading['class'] = 'chapter'
            chapters.append((heading['id'], heading.get_text()))
        elif heading.get_text() == 'Selected related work':
            heading['class'] = 'bibliography-title'
            for sibling in heading.find_next_siblings():
                if sibling.name == 'h2':break
                if sibling.name == 'p':sibling['class'] = 'reference'
    if len(chapters) != 7:raise ValueError('Expected exactly seven scientific sections')
    references=report.new_tag('section',attrs={'class':'bibliography'})
    bibliography_title=report.find('h2',string='Selected related work')
    bibliography_title.insert_after(references)
    node=references.next_sibling
    while node is not None:
        following=node.next_sibling;references.append(node);node=following
    for p in report.find_all('p'):
        if p.get_text().startswith(('The formal groupings draw on','Gemma also responds to role framing','Recent research offers practical starting points.')):p['class']='keep-together'
    report.find('h2')['class'] = 'subtitle'
    guide = guide_sections(root)
    images = list(report.find_all('img'))
    plate_roster = [image['src'] for image in images if image['src'] in STIMULUS_PLATES]
    if plate_roster != list(STIMULUS_PLATES):raise ValueError('Invalid stimulus plate roster')
    figures = []
    for image in images:
        source = image['src']
        if source in STIMULUS_PLATES:
            image.parent.replace_with(guide[STIMULUS_PLATES[source]])
            continue
        path = root/source
        if path.suffix != '.svg' or not path.is_file():raise ValueError('Missing local SVG: '+source)
        caption = image.get('alt','')
        if not re.match(r'Figure [1-7]\. ',caption):raise ValueError('Missing numbered figure caption: '+source)
        image['src']='data:image/svg+xml;base64,'+base64.b64encode(path.read_bytes()).decode('ascii');image['alt']=''
        figure=report.new_tag('figure',attrs={'class':'plate','data-source':source})
        parent=image.parent;image.extract();figure.append(image)
        cap=report.new_tag('figcaption');cap.string=caption;figure.append(cap);parent.replace_with(figure)
        figures.append({'source':source,'caption':caption})
    if len(figures)!=7:raise ValueError('Expected seven report figure plates')
    # Keep two short pre-figure text runs together through local spacing, not smaller type.
    starts = [(report.find('h3', string=re.compile(r'^3\.2 ')), 'figures/f4.svg'),
              (report.find(id='section-6'), 'figures/f6.svg')]
    for first, target in starts:
        wrapper=report.new_tag('section', attrs={'class':'compact-text'})
        first.insert_before(wrapper)
        node=first
        while node is not None:
            if getattr(node,'name',None)=='figure' and node.get('data-source')==target:break
            following=node.next_sibling;wrapper.append(node);node=following
    nav=report.new_tag('nav',attrs={'class':'toc','aria-label':'Contents'})
    label=report.new_tag('p');label.string='Contents';nav.append(label)
    for ident,text in chapters:
        link=report.new_tag('a',href='#'+ident);link.string=text;nav.append(link)
    extras=report.new_tag('p',attrs={'class':'extras'})
    for ident,label in [('STIM-A','Stimuli A–C'),('methods','Methods'),('PROMPT','Prompt'),('KEY','Code key'),('CREDITS','Image credits')]:
        link=report.new_tag('a',href='#'+ident);link.string=label;extras.append(link);extras.append(' · ')
    nav.append(extras);report.find(id='section-1').insert_before(nav)
    methods=BeautifulSoup(md.render((root/'methods.md').read_text()),'html.parser')
    for heading in methods.find_all('h2'):heading.name='h3'
    title=methods.find('h1');title.name='h2';title.string='Appendix A. Methods and technical notes';title['id']='methods';title['class']='appendix-title'
    body=BeautifulSoup(str(report)+str(methods)+''.join(str(guide[k])for k in ('PROMPT','KEY','CREDITS')),'html.parser')
    for link in list(body.find_all('a')):
        href=link.get('href','')
        if href=='methods.md':link['href']='#methods'
        elif href=='figures/stimuli/stimulus-guide.pdf':link['href']='#STIM-A'
        elif not href.startswith(('https://','http://','#')):link.unwrap()
    document='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Where Does Taste Live?</title><style>'+CSS+'</style></head><body><main>'+str(body)+'</main></body></html>'
    (root/'report.html').write_text(document)
    publication_page(root, document)
    plain=[]
    for node in body.select('h1,h2,h3,p,li,figcaption,pre,tr'):
        if node.find_parent('nav') or (node.name=='p' and node.find_parent(['li','td','th'])):continue
        text=' | '.join(c.get_text('',strip=False).strip()for c in node.find_all(['td','th'])) if node.name=='tr' else node.get_text('',strip=False).strip()
        if 'reference' in node.get('class',[]):
            for link in node.find_all('a'):
                text=text.replace(link.get_text(),link.get_text()+' ('+link['href']+')',1)
        if text:plain.append(('- 'if node.name=='li'else'')+text)
    (root/'report.txt').write_text('\n\n'.join(plain)+'\n')
    gallery=reading_gallery(root,body)
    return dict(scientific_sections=len(chapters),figures=figures,stimulus_plates=list(STIMULUS_PLATES.values()),materials=['PROMPT','KEY','CREDITS'],reading_gallery_figures=len(gallery),html_self_contained_figures=True)


def render(root, chrome, scratch):
    audit=build(root)
    if not chrome.is_file():raise FileNotFoundError('Chrome not found; supply --chrome PATH')
    scratch.mkdir(parents=True,exist_ok=True)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(root)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with tempfile.TemporaryDirectory(prefix='wdtl-report-chrome-',dir=scratch)as temp:
            command=[str(chrome),'--headless=new','--disable-gpu','--no-sandbox','--no-first-run',
                '--disable-background-networking','--disable-sync','--disable-component-update',
                '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost',
                '--user-data-dir='+str(Path(temp)/'profile'),'--virtual-time-budget=2000',
                '--no-pdf-header-footer','--print-to-pdf='+str(root/'report.pdf'),
                'http://127.0.0.1:%d/report.html'%server.server_port]
            result=subprocess.run(command,capture_output=True,text=True,timeout=120)
            if result.returncode:raise RuntimeError('Chrome failed: '+result.stderr[-4000:])
            pdf=root/'report.pdf'
            if not pdf.is_file()or not pdf.read_bytes().startswith(b'%PDF'):raise RuntimeError('PDF not produced')
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)
    audit.update(status='RENDERED',pdf_bytes=pdf.stat().st_size,execution='Existing local Chrome; loopback HTML; no model calls')
    print(json.dumps(audit,ensure_ascii=False,indent=2))
    return audit


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--chrome',type=Path,default=Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'))
    p.add_argument('--scratch',type=Path,default=Path.home()/'.hermes/cache/scratch')
    args=p.parse_args();render(args.root.resolve(),args.chrome,args.scratch.resolve())
