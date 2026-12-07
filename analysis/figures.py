"""Deterministic white-background figure export using Python's standard library.

Run after analysis.reproduce: python3 -m analysis.figures [--output figures]
Browser/PDF/PNG rendering is optional and separate: tools/render_figures.py.
"""
import argparse
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from . import figure_story,figures_open,figures_api

ORDER=('F1','F2','F3','F4','F5','F6','S1','S2')
NS={'s':'http://www.w3.org/2000/svg'}

CSS='''
*{box-sizing:border-box}html,body{margin:0;background:#fff;color:#202830;font-family:Arial,Helvetica,sans-serif}
main{max-width:1440px;margin:auto}nav{padding:28px 0 18px;font-size:20px;line-height:1.6;border-bottom:1px solid #dce2e7}
a{color:#376b91;text-decoration:none;margin-right:18px}nav p{color:#52616d;margin:8px 0}
.sheet{padding:30px 0 36px;break-after:page;page-break-after:always;border-bottom:1px solid #dce2e7}
.sheet:last-child{break-after:auto;page-break-after:auto}h1{font-size:30px;line-height:1.2;font-weight:600;margin:0 0 18px}
.art{width:100%}.art svg{display:block;width:100%;height:auto}.caption{font-size:18px;line-height:1.45;margin:16px 0 0;max-width:1400px}
.single nav{display:none}.single .sheet{border:0}.single main{margin:0 auto}
@page{size:A4 landscape;margin:7mm}
@media print{main{max-width:none;width:100%}nav{display:none}.sheet{padding:0;border:0}h1{font-size:19px;line-height:1.15;margin:0 0 5mm}
.art{height:155mm;display:flex;align-items:flex-start;justify-content:center}.art svg{width:100%;height:100%;object-fit:contain}
.caption{font-size:12.5px;line-height:1.35;margin:3mm 0 0;max-width:none}a{color:inherit}}
'''

QA_SCRIPT='''
(async()=>{await document.fonts.ready;
const only=new URLSearchParams(location.search).get('figure');
if(only){document.body.classList.add('single');for(const s of document.querySelectorAll('.sheet'))s.hidden=s.id!==only;}
const report=[];
for(const sheet of document.querySelectorAll('.sheet')){
 if(sheet.hidden)continue;const svg=sheet.querySelector('svg'),sr=svg.getBoundingClientRect();
 const texts=[...svg.querySelectorAll('text')].map(e=>({label:e.textContent,box:e.getBoundingClientRect()}));
 const outside=texts.filter(t=>t.box.left<sr.left-1||t.box.right>sr.right+1||t.box.top<sr.top-1||t.box.bottom>sr.bottom+1).map(t=>t.label);
 const overlaps=[];
 for(let i=0;i<texts.length;i++)for(let j=i+1;j<texts.length;j++){
  const a=texts[i].box,b=texts[j].box;
  if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>3)
   overlaps.push([texts[i].label,texts[j].label]);
 }
 report.push({id:sheet.id,height:Math.ceil(sheet.getBoundingClientRect().height),outside,overlaps});
}
const element=document.createElement('script');element.id='layout-report';element.type='application/json';element.textContent=JSON.stringify(report);document.body.appendChild(element);
})();
'''


def html(records):
    sections=[]
    for r in records:
        sections.append('<section class="sheet" id="'+r['id']+'"><h1>'+r['id']+' · '+escape(r['title'])+'</h1><div class="art">'+r['svg']+'</div><p class="caption">'+escape(r['caption'])+'</p></section>')
    nav='<nav><strong>Where Does Taste Live? · Figure review</strong><p>Six main figures and two supporting figures. Original white-background figure-export selection; the final reading gallery is assembled by tools/render_report.py.</p>'+''.join('<a href="#'+r['id']+'">'+r['id']+'</a>'for r in records)+'</nav>'
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Where Does Taste Live? — figures</title><style>'+CSS+'</style></head><body><main>'+nav+''.join(sections)+'</main><script>'+QA_SCRIPT+'</script></body></html>\n'


def run(root,output) -> dict:
    root,output=Path(root).resolve(),Path(output).resolve()
    if output==root or any(output==root/p or root/p in output.parents for p in ('data','analysis','tests','tools','sources')):
        raise ValueError('Figure output must not overwrite code or source data')
    load=lambda rel:json.loads((root/rel).read_text(encoding='utf-8'))
    results=load('outputs/results.json');models=load('data/models.json');inputs=load('data/intervention_reproduction/inputs.json')
    if results['audit']['status']!='PASS' or results['interventions']['verification']['status']!='PASS':
        raise ValueError('Figures require verified reductions')
    built=figure_story.build(results,models,load('data/stimuli.json'),inputs)+figures_open.build(results,models)+figures_api.build(results,models)
    by_id={r['id']:r for r in built}
    if set(by_id)!=set(ORDER) or len(built)!=len(ORDER):raise ValueError('Wrong figure set')
    records=[by_id[key]for key in ORDER]
    for r in records:
        tree=ET.fromstring(r['svg']);background=tree.find('s:rect',NS)
        if background is None or background.attrib.get('fill')!='#ffffff':raise ValueError('Figure requires white background')
        if any(float(t.attrib.get('font-size','22'))<20 for t in tree.findall('s:text',NS)):raise ValueError('Tiny figure text')
        if not r['caption'] or not all((root/p).exists()for p in r['source_tables']):raise ValueError('Unresolved caption/source')
        r['filename']=r['id'].lower()+'.svg'
    output.mkdir(parents=True,exist_ok=True)
    for r in records:(output/r['filename']).write_text(r['svg'],encoding='utf-8')
    (output/'index.html').write_text(html(records),encoding='utf-8')
    captions=['# Where Does Taste Live? — figure captions','',
        'Review draft. Figures describe the verified saved observations and intervention results.','']
    for r in records:captions+=['## '+r['id']+' · '+r['title'],'',r['caption'],'','Sources: '+', '.join('`'+p+'`'for p in r['source_tables']), '']
    (output/'captions.md').write_text('\n'.join(captions),encoding='utf-8')
    clean=[{k:v for k,v in r.items()if k!='svg'}for r in records]
    verification=dict(status='PASS',figures=list(ORDER),main_figures=6,supporting_figures=2,
        background='white',minimum_svg_text_px=20,style='neutral sans-serif, restrained colour, labelled units',
        source_results_status=results['audit']['status'],source_interventions_status=results['interventions']['verification']['status'],
        uncertainty='Descriptive fixed observations/directions, no invented intervals',review_status='AWAITING_NASTYA_REVIEW')
    payload=dict(figures=clean,verification=verification)
    (output/'figure_data.json').write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    return payload


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=Path('figures'))
    a=p.parse_args();print(json.dumps(run(Path(__file__).resolve().parents[1],a.output)['verification'],indent=2))
