"""Candidate labelled F2 and open baselines; no archive, network or inference.

python3 -m analysis.open_baseline_figures [--output figures/open-review]
The first reviewed gallery remains intact until the replacement is approved.
"""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import statistics as st
from .figure_draw import Canvas,BLUE,GRID,INK,SECONDARY
from .figures_open import _label,_matched,_family_order
from .figures import html
from .open_weights import PAIRS,CONDITIONS


def analyze(results,models) -> dict:
    registry={m['model_id']:m for m in models if m['kind']=='open'}
    profiles=results['open']['bare_pairs']
    source={}
    for r in profiles:
        key=r['model_id'],r['condition'],r['pair_id']
        if key in source or key[0]not in registry or key[1]not in CONDITIONS or key[2]not in PAIRS:
            raise ValueError('Duplicate or unknown open profile cell')
        q,left,right=PAIRS[key[2]]
        p=r['paired_probability_i']
        if r['artwork_i']!=left.lower() or r['artwork_j']!=right.lower() or r['quartet']!=q:
            raise ValueError('Bad artwork alignment')
        if not isinstance(p,(int,float))or isinstance(p,bool)or not math.isfinite(p)or not 0<=p<=1:
            raise ValueError('Invalid paired probability')
        if r['cohort']!=registry[key[0]]['cohort']:
            raise ValueError('Cohort mismatch')
        source[key]=r
    expected={(m,c,p)for m in registry for c in CONDITIONS for p in PAIRS}
    if set(source)!=expected:raise ValueError('Incomplete open baseline geometry')
    historical,native=_matched(results,registry)
    groups=_family_order(historical+native)
    order=[g[stage]for g in groups for stage in ('base_model_id','post_model_id')]
    if len(order)!=12 or len(set(order))!=12:raise ValueError('Expected six matched checkpoint pairs')
    distances=[]
    for a,b in itertools.combinations(order,2):
        value=100*st.mean(abs(source[a,'anonymous',p]['paired_probability_i']-source[b,'anonymous',p]['paired_probability_i'])for p in sorted(PAIRS))
        distances.append(dict(left_model_id=a,right_model_id=b,
            left_cohort=registry[a]['cohort'],right_cohort=registry[b]['cohort'],
            cross_cohort=registry[a]['cohort']!=registry[b]['cohort'],n_pairs=18,mad_pp=value))
    artworks=[]
    for mid in order:
        for q in 'ABC':
            for i in range(1,5):
                item=(q+str(i)).lower()
                edges=[source[mid,'anonymous',p]for p in sorted(PAIRS)if item in (source[mid,'anonymous',p]['artwork_i'],source[mid,'anonymous',p]['artwork_j'])]
                if len(edges)!=3:raise ValueError('Artwork requires three within-quartet opponents')
                values=[e['paired_probability_i']if e['artwork_i']==item else 1-e['paired_probability_i']for e in edges]
                artworks.append(dict(model_id=mid,cohort=registry[mid]['cohort'],quartet=q,artwork_id=item.upper(),opponents=3,mean_probability_pct=100*st.mean(values)))
    return dict(model_order=order,matched_groups=groups,profiles=profiles,distances=distances,artworks=artworks,
                distance_estimand='Mean absolute difference in paired-logit content probabilities over 18 anonymous pairs, pp',
                artwork_estimand='Mean paired-logit content probability against the other three items of the same quartet, percent')


def paired_display(data,registry):
    c=Canvas(title='Directly labelled base/post probabilities')
    groups=data['matched_groups'];source={(r['model_id'],r['condition'],r['pair_id']):r for r in data['profiles']}
    starts=[230+i*180 for i in range(6)]
    for x in (590,950,1130):c.line(x,45,x,718,width=2)
    for group,x in zip(groups,starts):
        label=_label(registry[group['base_model_id']]);words=label.rsplit(' ',1)
        c.multiline(x+90,65,words,size=21,line_height=25,anchor='middle',weight='bold')
        for j,stage in enumerate(('Base','Post')):c.text(x+(j+.5)*90,125,stage,size=21,anchor='middle')
    c.text(24,125,'Comparison',size=21,fill=SECONDARY)
    cells=[]
    for qi,q in enumerate('ABC'):
        top=170+qi*192
        c.text(24,top-12,q+' · '+{'A':'apples','B':'portraits','C':'landscapes'}[q],size=20,weight='bold')
        for ri,pid in enumerate(p for p in sorted(PAIRS)if PAIRS[p][0]==q):
            y=top+ri*27;_,left,right=PAIRS[pid]
            c.text(24,y+21,left+' vs '+right,size=21)
            for group,x in zip(groups,starts):
                for j,stage in enumerate(('base_model_id','post_model_id')):
                    r=source[group[stage],'anonymous',pid]
                    value=r['paired_probability_i']*100
                    c.heat_cell(x+j*90,y,90,27,value,size=20)
                    cells.append(dict(model_id=r['model_id'],pair_id=pid,probability_of=left,over=right,probability_pct=value))
    c.colorbar(230,755,360,100,'Probability of the left-named artwork (%)')
    c.multiline(720,741,['Read each row from Base to Post.','Above 50: left ID favoured. Below 50: right ID favoured.'],size=21,line_height=30)
    a=source['llama-3.1-70b-base','anonymous','a1-a2']['paired_probability_i']*100
    b=source['llama-3.1-70b-instruct','anonymous','a1-a2']['paired_probability_i']*100
    c.text(230,829,'Example: Llama, A1 vs A2 → probability assigned to A1: %.1f%% base, %.1f%% post.'%(a,b),size=21,fill=SECONDARY)
    return dict(id='F2R',title='Base and post-trained choices, with the comparisons visible',svg=c.finish(),data=dict(cells=cells,condition='anonymous'),
                source_tables=['outputs/tables/open_bare_pairs.csv','outputs/tables/open_geometry.csv'],
                caption='Bare, anonymous comparisons for all 18 within-quartet pairs and all 12 checkpoints. Each cell gives the probability assigned to the left-named artwork in that row, expressed as a percentage. Values above 50 favour the left ID; values below 50 favour the right ID. Adjacent columns compare Base and Post within each model family. Probabilities use the paired-logit content measure, sigmoid((ABmargin−BAmargin)/2), combining both display orders.')


def distance_display(data,registry):
    c=Canvas(title='Open-weight anonymous baseline distances')
    distance={frozenset((r['left_model_id'],r['right_model_id'])):r['mad_pp']for r in data['distances']}
    members=data['model_order'];cell=46;gx=355;gy=85
    for i,mid in enumerate(members):
        c.text(gx+(i+.5)*cell,60,str(i+1),size=22,anchor='middle')
        c.text(24,gy+(i+.5)*cell+7,str(i+1)+' · '+_label(registry[mid])+' · '+registry[mid]['stage'],size=20)
        for j,other in enumerate(members):
            value=0 if mid==other else distance[frozenset((mid,other))]
            c.heat_cell(gx+j*cell,gy+i*cell,cell,cell,value,max_value=60,size=20)
    for boundary in (4,8,10):
        c.line(gx+boundary*cell,gy,gx+boundary*cell,gy+12*cell,stroke=SECONDARY,width=2)
        c.line(24,gy+boundary*cell,gx+12*cell,gy+boundary*cell,stroke=GRID,width=2)
    c.multiline(970,155,['Columns follow the row numbers.','','1–4 · Gemma','5–8 · Qwen','9–10 · Mistral','11–12 · Llama','','Base then post within each pair.'],size=23,line_height=34)
    c.colorbar(355,715,440,60,'Mean absolute pair-profile difference (pp)')
    c.multiline(24,797,['Smaller distance = more similar anonymous pair probabilities.','Each cell compares two checkpoint profiles over 18 artwork pairs.'],size=22,line_height=30)
    return dict(id='O1',title='Open-weight baseline distances, grouped by family',svg=c.finish(),data=dict(distances=data['distances'],model_order=data['model_order'],color_scale_max_pp=60),
                source_tables=['outputs/tables/open_bare_pairs.csv'],
                caption='Baseline distances among all 12 open checkpoints, grouped by family with adjacent Base/Post entries. Each cell gives the mean absolute difference over 18 anonymous artwork-pair probabilities, in percentage points. Smaller values indicate more similar profiles. The matrix is symmetric, with a zero diagonal and a fixed 0–60 pp colour scale. Column numbers follow the row roster; lines separate the Gemma, Qwen, Mistral and Llama groups.')


def artwork_display(data,registry,results):
    c=Canvas(title='Open-weight within-quartet preference probabilities')
    x=260;cw=67
    lookup={(r['model_id'],r['artwork_id']):r for r in data['artworks']}
    c.text(24,95,'Checkpoint · stage',size=20,fill=SECONDARY)
    for qi,(q,title)in enumerate((('A','apples'),('B','portraits'),('C','landscapes'))):
        c.text(x+(qi*4+2)*cw,43,q+' · '+title,weight='bold',anchor='middle')
        for j in range(4):c.text(x+(qi*4+j+.5)*cw,95,q+str(j+1),size=21,anchor='middle')
        if qi:c.line(x+qi*4*cw,70,x+qi*4*cw,681,stroke=SECONDARY,width=2)
    c.multiline(1150,72,['Stable','pairs / 18'],size=20,anchor='middle',line_height=23)
    c.multiline(1320,72,['Order gap','median pp'],size=20,anchor='middle',line_height=23)
    geometry=[]
    for i,mid in enumerate(data['model_order']):
        y=140+i*39+sum(15 for boundary in (4,8,10)if i>=boundary)
        if i in (4,8,10):c.line(24,y-7,1405,y-7,stroke=GRID)
        c.text(24,y+27,_label(registry[mid])+' · '+registry[mid]['stage'],size=20)
        for qi,q in enumerate('ABC'):
            for j in range(4):c.heat_cell(x+(qi*4+j)*cw,y,cw,39,lookup[mid,q+str(j+1)]['mean_probability_pct'],size=20)
        geo=results['open']['geometry'][mid]['anonymous'];geometry.append(dict(geo))
        c.text(1150,y+27,str(geo['hard_order_consistent'])+'/18',size=21,anchor='middle')
        c.text(1320,y+27,'%.1f'%(geo['median_orientation_probability_gap']*100),size=21,anchor='middle')
    c.colorbar(260,745,400,100,'Mean chance against the three quartet opponents (%)')
    c.multiline(790,728,['Higher = preferred more within that quartet.','Scores average three paired probabilities.'],size=21,line_height=31)
    c.text(24,831,'Stable: same winner after reversal. Gap: median absolute AB–BA probability difference.',size=21,fill=SECONDARY)
    return dict(id='O2',title='What the open checkpoints prefer within each quartet',svg=c.finish(),data=dict(artworks=data['artworks'],geometry=geometry),
                source_tables=['outputs/tables/open_bare_pairs.csv','outputs/tables/open_geometry.csv'],
                caption='Artwork preference profiles under bare, anonymous prompts. Each score is the mean order-adjusted probability of choosing that artwork against the other three members of its quartet, with equal opponent weights. Darker cells indicate higher mean probabilities. Rows place Base and Post adjacent within family. Stable pairs count comparisons with the same winner under both display orders; Order gap gives the median absolute AB–BA probability difference in percentage points.')


def run(root,output) -> dict:
    root,output=Path(root).resolve(),Path(output).resolve()
    if output==root or any(output==root/p or root/p in output.parents for p in ('data','analysis','tests','tools','sources')):
        raise ValueError('Output may not overwrite code or source data')
    results=json.loads((root/'outputs/results.json').read_text());models=json.loads((root/'data/models.json').read_text())
    if results['audit']['status']!='PASS':raise ValueError('Verified reductions required')
    data=analyze(results,models);registry={m['model_id']:m for m in models if m['kind']=='open'}
    records=[paired_display(data,registry),distance_display(data,registry),artwork_display(data,registry,results)]
    output.mkdir(parents=True,exist_ok=True)
    for r in records:
        r['filename']=r['id'].lower()+'.svg';(output/r['filename']).write_text(r['svg'])
    page=html(records).replace('Six main figures and two supporting figures. Original white-background figure-export selection; the final reading gallery is assembled by tools/render_report.py.','Open-weight revision candidates: labelled F2, baseline distances and within-quartet probabilities. The first reviewed gallery remains intact.')
    (output/'index.html').write_text(page)
    for filename,rows in [('pair_probabilities.csv',data['profiles']),('baseline_distances.csv',data['distances']),('artwork_probabilities.csv',data['artworks'])]:
        with (output/filename).open('w',newline='')as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    payload=dict(figures=[{k:v for k,v in r.items()if k!='svg'}for r in records],verification=dict(status='PASS',figures=[r['id']for r in records],checkpoints=12,anonymous_pair_cells=216,retained_all_condition_cells=648,descriptive_profile_distances=len(data['distances']),artwork_scores=144,execution='CPU; repository data only; no inference/network/archive',new_reductions=['all-checkpoint descriptive baseline MAD','within-quartet mean paired probabilities'],review_status='AWAITING_NASTYA_REVIEW'))
    (output/'figure_data.json').write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')
    (output/'captions.txt').write_text('\n\n'.join(r['id']+' · '+r['title']+'\n'+r['caption']for r in records)+'\n')
    return payload


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=Path('figures/open-review'))
    a=p.parse_args();print(json.dumps(run(Path(__file__).resolve().parents[1],a.output)['verification'],indent=2))
