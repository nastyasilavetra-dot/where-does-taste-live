"""Render the local SVG review gallery to PDF and individual PNGs.

Uses an existing Chrome installation, no package installation or external URL.
Run: python3 tools/render_figures.py [--figures figures] [--qa-only]
"""
import argparse
import functools
import http.server
from html import unescape
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import threading


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,format,*args):pass


def render(directory,chrome,scratch,qa_only=False,pdf_name='wdtl-figures-review.pdf'):
    directory=Path(directory).resolve();chrome=Path(chrome)
    if Path(pdf_name).name!=pdf_name or Path(pdf_name).suffix!='.pdf':
        raise ValueError('PDF name must be a local .pdf filename')
    if not chrome.is_file():raise FileNotFoundError('Chrome not found; supply --chrome PATH')
    if not (directory/'index.html').is_file():raise FileNotFoundError('Run python3 -m analysis.figures first')
    manifest=json.loads((directory/'figure_data.json').read_text())
    expected=[r['id']for r in manifest.get('reading_figures',manifest['figures'])]
    if not expected or len(expected)!=len(set(expected)):raise ValueError('Invalid figure roster')
    scratch=Path(scratch).resolve();scratch.mkdir(parents=True,exist_ok=True)
    handler=functools.partial(QuietHandler,directory=str(directory))
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    url='http://127.0.0.1:%d/index.html'%server.server_port
    try:
        with tempfile.TemporaryDirectory(prefix='wdtl-figure-chrome-',dir=scratch)as temp:
            base=[str(chrome),'--headless=new','--disable-gpu','--no-sandbox','--no-first-run','--disable-sync',
                '--disable-background-networking','--disable-component-update','--disable-default-apps',
                '--metrics-recording-only','--hide-scrollbars','--force-device-scale-factor=1',
                '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost','--user-data-dir='+str(Path(temp)/'profile')]
            def call(flags,target=url):
                proc=subprocess.run(base+flags+[target],capture_output=True,text=True,timeout=90)
                if proc.returncode:raise RuntimeError('Chrome failed: '+proc.stderr[-4000:])
                if '--dump-dom' in flags and not proc.stdout:
                    raise RuntimeError('Chrome returned an empty DOM: '+proc.stderr[-6000:])
                return proc.stdout
            dom=call(['--window-size=1600,1200','--virtual-time-budget=1500','--dump-dom'])
            match=re.search(r'<script[^>]+id="layout-report"[^>]*>(.*?)</script>',dom,re.S)
            if not match:
                debug=scratch/'wdtl-figure-dom.html';debug.write_text(dom)
                raise RuntimeError('Chrome did not return the layout report; DOM saved at '+str(debug))
            report=json.loads(unescape(match.group(1)))
            if [r['id']for r in report]!=expected:raise ValueError('Rendered figures differ from the exported roster')
            audit: dict = dict(status='PASS'if not any(r['outside']or r['overlaps']for r in report)else'NEEDS_LAYOUT_FIX',
                figures=report,external_services=False,renderer='Existing local Chrome; loopback HTML only')
            if not qa_only:
                pdf=directory/pdf_name
                call(['--no-pdf-header-footer','--print-to-pdf='+str(pdf),'--virtual-time-budget=1500'])
                if not pdf.exists()or not pdf.read_bytes().startswith(b'%PDF'):raise RuntimeError('PDF not produced')
                previews=directory/'previews';previews.mkdir(exist_ok=True)
                for item in report:
                    png=previews/(item['id'].lower()+'.png')
                    height=math.ceil(item['height'])+20
                    call(['--window-size=1600,%d'%height,'--virtual-time-budget=1500','--screenshot='+str(png)],url+'?figure='+item['id'])
                    if not png.exists()or not png.read_bytes().startswith(b'\x89PNG'):raise RuntimeError('PNG not produced')
                audit.update(pdf=pdf.name,png_previews=len(report))
            (directory/'render_check.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
            print(json.dumps(dict(status=audit['status'],figures=len(report),
                outside_text=sum(len(r['outside'])for r in report),
                text_overlaps=sum(len(r['overlaps'])for r in report),pdf=audit.get('pdf'),png_previews=audit.get('png_previews',0)),indent=2))
            return audit
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--figures',type=Path,default=Path('figures'))
    p.add_argument('--chrome',type=Path,default=Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'))
    p.add_argument('--scratch',type=Path,default=Path.home()/'.hermes/cache/scratch')
    p.add_argument('--qa-only',action='store_true')
    p.add_argument('--pdf-name',default='wdtl-figures-review.pdf')
    a=p.parse_args();render(a.figures,a.chrome,a.scratch,a.qa_only,a.pdf_name)
