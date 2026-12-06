"""Render report.md + methods.md with local SVGs and existing Chrome.

Optional document tools: markdown-it-py and beautifulsoup4. Numerical analysis
and SVG generation remain standard-library-only. No installation or model calls.
Run from the repository root: python3 tools/render_report.py
"""
import argparse
import base64
import functools
import http.server
import json
from pathlib import Path
import re
import subprocess
import tempfile
import threading

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt


CSS = """
@page {size:A4; margin:18mm 19mm 20mm;
 @bottom-left {content:'Where Does Taste Live?';font:8pt Arial;color:#777}
 @bottom-right {content:counter(page);font:8pt Arial;color:#777}}
@page plate {size:A4 landscape; margin:9mm 10mm 15mm;
 @bottom-left {content:'Where Does Taste Live? · Figures';font:8pt Arial;color:#777}
 @bottom-right {content:counter(page);font:8pt Arial;color:#777}}
*{box-sizing:border-box} html{background:#fff;color:#20242a}
body{font-family:Arial,Helvetica,sans-serif;font-size:11.2pt;line-height:1.44;margin:0}
main{max-width:970px;margin:40px auto;padding:0 36px}
h1,h2,h3{font-weight:600;line-height:1.19;break-after:avoid}
h1{font-size:30pt;letter-spacing:-.7px;margin:0 0 15px}
h2{font-size:19pt;letter-spacing:-.25px;margin:30px 0 16px}
h3{font-size:13.6pt;margin:23px 0 10px}
p{margin:0 0 8px;orphans:3;widows:3;overflow-wrap:anywhere}
a{color:#344d69;text-decoration:none} code{font:9.1pt Menlo,monospace}
strong{font-weight:600} ul{padding-left:22px;margin:8px 0 16px} li{margin:4px 0}
hr{border:0;border-top:1px solid #d5d9de;margin:30px 0}
.subtitle{font-size:16pt;font-weight:400;color:#505761;line-height:1.35;margin:0 0 12px}
.toc{margin:22px 0 32px;padding:15px 0 12px;border-top:1px solid #d5d9de;border-bottom:1px solid #d5d9de;break-inside:avoid}
.toc p{font-size:10pt;font-weight:600;margin:0 0 7px}.toc a{display:block;font-size:10pt;line-height:1.65}
.plate{page:plate;break-before:page;break-after:page;break-inside:avoid;margin:30px 0;padding:0}
.plate img{width:100%;height:auto;max-height:160mm;display:block;object-fit:contain;object-position:center}
figcaption{font-size:10pt;line-height:1.36;margin-top:7mm;color:#303740;overflow-wrap:anywhere}
.appendix-title{break-before:page;margin-top:0}
@media print{main{max-width:none;margin:0;padding:0} .plate{margin:0} h2.chapter{break-before:page;margin-top:0}
 .toc{margin-bottom:0} a{color:inherit} body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def build(root):
    md = MarkdownIt('commonmark', {'html': False})
    report = BeautifulSoup(md.render((root/'report.md').read_text()), 'html.parser')
    chapters = []
    for heading in report.find_all('h2'):
        match = re.match(r'^([1-7])\. ', heading.get_text())
        if match:
            heading['id'] = 'section-'+match.group(1)
            heading['class'] = 'chapter'
            chapters.append((heading['id'], heading.get_text()))
    if len(chapters) != 7:
        raise ValueError('Expected exactly seven scientific sections')
    subtitle = report.find('h2')
    subtitle['class'] = 'subtitle'
    nav = report.new_tag('nav', attrs={'class':'toc', 'aria-label':'Contents'})
    label = report.new_tag('p');label.string='Contents';nav.append(label)
    for ident, text in chapters:
        link=report.new_tag('a',href='#'+ident);link.string=text;nav.append(link)
    report.find(id='section-1').insert_before(nav)
    figures=[]
    for image in list(report.find_all('img')):
        source=image['src'];path=root/source
        if path.suffix!='.svg' or not path.is_file():
            raise ValueError('Missing local SVG: '+source)
        caption=image.get('alt','')
        if not re.match(r'Figure [1-7]\. ',caption):
            raise ValueError('Missing numbered figure caption: '+source)
        image['src']='data:image/svg+xml;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
        image['alt']=''
        figure=report.new_tag('figure',attrs={'class':'plate'})
        parent=image.parent;image.extract();figure.append(image)
        cap=report.new_tag('figcaption');cap.string=caption;figure.append(cap)
        parent.replace_with(figure)
        figures.append({'source':source,'caption':caption})
    if len(figures)!=7:
        raise ValueError('Expected seven report figure plates')
    methods=BeautifulSoup(md.render((root/'methods.md').read_text()),'html.parser')
    for heading in methods.find_all('h2'):
        heading.name='h3'
    title=methods.find('h1');title.name='h2';title.string='Appendix. Methods and technical notes'
    title['id']='methods';title['class']='appendix-title'
    body=BeautifulSoup(str(report)+str(methods),'html.parser')
    # Local repository paths stay readable; the standalone PDF has no loopback links.
    for link in list(body.find_all('a')):
        href=link.get('href','')
        if href=='methods.md':link['href']='#methods'
        elif not href.startswith(('https://','http://','#')):link.unwrap()
    document='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Where Does Taste Live?</title><style>'+CSS+'</style></head><body><main>'+str(body)+'</main></body></html>'
    (root/'report.html').write_text(document)
    plain=[]
    for node in body.select('h1,h2,h3,p,li,figcaption'):
        if node.find_parent('nav') or (node.name=='p' and node.find_parent('li')):continue
        text=node.get_text('',strip=False).strip()
        if text:plain.append(('- 'if node.name=='li'else'')+text)
    (root/'report.txt').write_text('\n\n'.join(plain)+'\n')
    return {'scientific_sections':len(chapters),'figures':figures,'html_self_contained_figures':True}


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
