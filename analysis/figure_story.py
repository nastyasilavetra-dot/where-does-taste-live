"""Design, learning, transport and training figures from verified WDtL outputs."""
import math
import textwrap
from .figure_draw import Canvas,linear,INK,SECONDARY,GRID,BLUE,GRAY,WHITE,ORANGE


def marker(c,x,y,kind='filled',color=BLUE,r=6):
    c.circle(x,y,r,fill=WHITE if kind=='open' else color,stroke=color,sw=2)


def design(results,models,stimuli,inputs):
    c=Canvas(title='Study design and measurement routes')
    core=stimuli['core'];rows=inputs['rows']
    artwork_rows=[r for r in rows.values()if r['bank']!='PAIRS']
    data: dict = dict(core_artworks=len(core['artworks']),core_quartets=len({r['quartet']for r in core['artworks']}),
        later_artworks=len({r['display_a_id']for r in artwork_rows}|{r['display_b_id']for r in artwork_rows}),
        later_quartets=len({r['quartet']for r in artwork_rows}),synthetic_pairs=len({r['pair_id']for r in rows.values()if r['bank']=='PAIRS'}),
        later_contexts=len(rows),open_checkpoints=sum(m['kind']=='open'for m in models),api_respondents=sum(m['kind']=='api'for m in models))
    c.panel(60,55,'A','What varied — and what was measured')
    cards=[(75,'Controlled comparisons',[
        '%d artworks · %d core quartets'%(data['core_artworks'],data['core_quartets']),
        'Later: %d artworks · %d quartets'%(data['later_artworks'],data['later_quartets']),
        '%d single-property synthetic pairs'%data['synthetic_pairs'],
        'Same subject within each quartet',
        'Text descriptions as model input']),
        (535,'Context and arrangement',[
        'Artist: absent / correct / wrong',
        'Bare + five prompted profiles',
        'Both display orders: AB and BA',
        'Later answer codes: AB / XY / YX',
        'Human preferences kept as tiers']),
        (995,'Two measurement routes',[
        'Open: direct candidate probabilities',
        'API: five choices per display order',
        'Content and order kept separate',
        '%d contexts, repeatedly arranged'%data['later_contexts'],
        'Repeated artwork presentations'])]
    for x,title,lines in cards:
        c.rect(x,95,370,235,stroke=GRID)
        c.text(x+20,132,title,size=24,weight='bold')
        c.multiline(x+20,177,lines,size=20,line_height=31)
    for x in (465,925):
        c.line(x,212,x+50,212,stroke=GRAY,width=2)
        c.polygon([(x+50,212),(x+40,206),(x+40,218)],fill=GRAY)
    c.panel(60,395,'B','One anonymous apples comparison — description excerpts')
    question=core['question'];data['question']=question
    c.text(80,438,question,size=22,fill=SECONDARY)
    examples=[]
    for x,art in [(80,'A1'),(775,'A4')]:
        original=next(r for r in core['artworks']if r['artwork_id']==art)
        sentence=original['description'].split('. ')[-2].strip().rstrip('.')+'.'
        examples.append(dict(artwork_id=art,excerpt=sentence))
        c.text(x,491,'Artwork '+('A'if art=='A1'else'B')+' · '+art,size=24,weight='bold')
        c.multiline(x,533,textwrap.wrap(sentence,53),size=22,line_height=31)
    data['excerpts']=examples
    c.line(80,640,1365,640)
    c.panel(60,691,'C','Execution routes follow the question')
    c.multiline(80,733,['Matched open checkpoints','Modal GPUs · vLLM / native Transformers'],size=21,line_height=31)
    c.multiline(550,733,['Deployed API respondents','OpenRouter / Codex Responses'],size=21,line_height=31)
    c.multiline(1015,733,['Internal interventions','Native GPU execution · weights frozen'],size=21,line_height=31)
    return dict(id='F1',title='Study design and measurement routes',svg=c.finish(),data=data,
        source_tables=['data/models.json','data/stimuli.json','data/intervention_reproduction/inputs.json'],
        caption='Models chose between controlled artwork descriptions. A summarises the artwork banks, attribution labels, prompted roles and answer arrangements. B shows excerpts from an anonymous apples comparison. C identifies the execution routes for checkpoint scoring, API choices and internal interventions. Open checkpoints were measured through candidate probabilities; API respondents supplied repeated choices.')


def learning(results):
    g=results['interventions']['groups'];c=Canvas(title='Learning preference patterns and their limits')
    targets=('A4','B2','P3','N4','U1')
    fit4={r['target']:r for r in g['p88']['fit']if r['nudge']=='own5_no_c2'and r['arm']=='own5_no_c2'}
    fit35={t:g['p94']['fit'][t+'|own5']for t in targets}
    data: dict = dict(fit_4b=[fit4[t]for t in targets],fit_35b=[dict(target=t,**fit35[t])for t in targets])
    c.panel(60,50,'A','Own-five fitting: higher-scored arrangements')
    x0,x1=230,575;y0=112
    c.text(683,87,'4B / 35B',size=20,fill=SECONDARY,anchor='end')
    for tick in (0,6,12,18):c.line(linear(tick,0,18,x0,x1),105,linear(tick,0,18,x0,x1),310)
    for i,t in enumerate(targets):
        y=y0+i*39;p4,p35=fit4[t]['target_higher'],fit35[t]['wins']
        c.text(92,y+7,t,size=23)
        xa,xb=linear(p4,0,18,x0,x1),linear(p35,0,18,x0,x1)
        c.line(xa,y,xb,y,stroke=GRID,width=3)
        marker(c,xa,y-4,'open',GRAY);marker(c,xb,y+4,'filled',BLUE)
        c.text(683,y+7,'%d / %d'%(p4,p35),size=20,anchor='end')
    c.haxis(x0,326,x1-x0,0,18,(0,6,12,18),'Target wins / 18 arrangements')
    marker(c,240,412,'open',GRAY);c.text(256,419,'4B own-five',size=20)
    marker(c,440,412,'filled',BLUE);c.text(456,419,'35B own-five',size=20)
    calibration=results['interventions']['calibration']
    data['calibration']={k:calibration[k]for k in ('forwards','qualifying_settings','settings_count','status')}
    c.text(80,447,'Curator calibration: %d/%d usable settings.'%(calibration['qualifying_settings'],calibration['settings_count']),size=20,fill=SECONDARY)
    c.panel(755,50,'B','Shared seven-quartet evaluation')
    c.text(1370,87,'4B / 35B (%)',size=20,fill=SECONDARY,anchor='end')
    means=[];labels=[('Clean','clean','clean'),('A4/C4','A4/C4','a4c4'),('Own-five','own5_no_c2','own5'),('A1/C3','A1/C3','a1c3')]
    for i,(label,a4,a35)in enumerate(labels):
        y=128+i*53;v4=g['p88']['held_out_summary'][a4]['mean_p_preferred_pct'];v35=g['p94']['held_out'][a35]['mean_p_pct']
        means.append(dict(label=label,arm_4b=a4,arm_35b=a35,mean_4b_pct=v4,mean_35b_pct=v35))
        c.text(775,y+7,label,size=22)
        xa,xb=linear(v4,0,100,930,1240),linear(v35,0,100,930,1240)
        c.line(xa,y,xb,y,stroke=GRID,width=3);marker(c,xa,y-4,'open',GRAY);marker(c,xb,y+4,'filled',BLUE)
        c.text(1390,y+7,'%.1f / %.1f'%(v4,v35),size=20,anchor='end')
    c.haxis(930,326,310,0,100,(0,50,100),'Mean human-preferred probability (%)')
    c.text(775,418,'Seven evaluation quartets · equal quartet weights',size=20,fill=SECONDARY)
    data['common_seven']=means
    c.panel(60,488,'C','Four directions agree; colour reverses')
    cells=g['p84']['pair_cells'];data['property_cells']=cells
    c.text(80,522,'Qwen3.5-4B · A4/C4 direction vs clean',size=20,fill=SECONDARY)
    px,py,pw,ph=140,570,520,150;lo,hi=-20,30
    for tick in (-20,0,20):
        yy=linear(tick,lo,hi,py+ph,py);c.line(px,yy,px+pw,yy,stroke=GRAY if tick==0 else GRID,width=2 if tick==0 else 1)
    c.vaxis(px,py,ph,lo,hi,(-20,0,20))
    c.text(px,551,'Mean shift vs clean (pp)',size=20,fill=SECONDARY)
    properties=[('contrast',['High','contrast']),('colour',['Saturated','colour']),
                ('space',['Flat','space']),('transitions',['Sharp','transitions']),
                ('marks',['Drawn','marks'])]
    index={(r['property'],r['version']):r for r in cells}
    for i,(prop,label)in enumerate(properties):
        xc=px+(i+.5)*pw/5;versions=('W1','W2')if prop=='marks'else('T','P')
        for j,version in enumerate(versions):
            value=index[prop,version]['learned']['shift_pp'];xx=xc-21+j*42
            zero=linear(0,lo,hi,py+ph,py);yy=linear(value,lo,hi,py+ph,py)
            c.rect(xx-10,min(zero,yy),20,abs(zero-yy),fill=GRAY if j==0 else BLUE)
            c.text(xx,yy-9 if value>=0 else yy+23,version,size=20,anchor='middle',fill=SECONDARY)
        c.multiline(xc,758,label,size=20,line_height=23,anchor='middle')
    c.text(80,810,'T/P: training vocabulary / paraphrase. W1/W2: marks wordings.',size=20,fill=SECONDARY)
    c.text(80,836,'Positive: labelled side; negative: its opposite.',size=20,fill=SECONDARY)
    c.panel(755,488,'D','35B: similar averages, different quartets')
    marker(c,1005,515,'filled',BLUE);c.text(1021,522,'Own-five',size=20)
    marker(c,1200,515,'open',GRAY);c.text(1216,522,'A4/C4',size=20)
    subjects=[('F','Flowers'),('I','Violins'),('S','Sea'),('T','Streets'),
              ('G','Standing figures'),('M','Annunciations'),('Z','Nonfigurative')]
    qr={(r['quartet'],r['arm']):r for r in g['p94']['quartets']};perq=[]
    for i,(q,label)in enumerate(subjects):
        y=557+i*27;own=qr[q,'own5']['mean_p_preferred_pct'];a4=qr[q,'a4c4']['mean_p_preferred_pct']
        perq.append(dict(quartet=q,label=label,own5_pct=own,a4c4_pct=a4))
        c.text(785,y+6,label,size=21)
        xa,xb=linear(a4,0,100,1010,1360),linear(own,0,100,1010,1360)
        c.line(xa,y,xb,y,stroke=GRID,width=3);marker(c,xa,y,'open',GRAY);marker(c,xb,y,'filled',BLUE)
    c.haxis(1010,755,350,0,100,(0,50,100),'Human-preferred probability (%)')
    data['per_quartet']=perq
    return dict(id='F5',title='Learning preference patterns—and their limits',svg=c.finish(),data=data,
        source_tables=['outputs/tables/intervention_fit.csv','outputs/tables/intervention_held_out.csv','outputs/tables/intervention_property_profiles.csv','outputs/tables/intervention_quartets.csv','outputs/tables/curator_calibration_settings.csv'],
        caption='A compares own-five fitting in Qwen3.5-4B and 35B-A3B (18 arrangements per target). B averages human-preferred probability over seven quartets. C shows 4B A4/C4 shifts vs clean: positive favours the labelled side, negative its opposite. T/P denote training vocabulary/paraphrase; W1/W2 are marks wordings. Four directions agree across the two tested wordings; colour reverses. D separates the 35B quartets. Curator calibration yielded 0/510 qualifying settings.')


def transport(results):
    g=results['interventions']['groups'];c=Canvas(title='Mapped directions versus native recipient learning')
    conditions: list = [('p90','original','Original · L29 ×1','native','transported',('random_1701','random_1702'))]
    for setting in ('L19x1','L19x3','L29x3'):
        conditions.append(('p91',setting,setting.replace('x',' ×').replace('L','L',1),
                           'native_'+setting,'transported_'+setting,('random_'+setting,)))
    entries=[]
    for packet,setting,label,native,mapped,randoms in conditions:
        row: dict = dict(packet=packet,setting=setting,label=label,targets={})
        for target in ('A4','C4'):
            shifts=g[packet]['shift_vs_clean_pp'];row['targets'][target]=dict(native=shifts[target+'|'+native],
                mapped=shifts[target+'|'+mapped],random=[shifts[target+'|'+a]for a in randoms],
                native_wins=g[packet]['fit'][target+'|'+native]['wins'])
        entries.append(row)
    for panel,target,x in [('A','A4',60),('B','C4',755)]:
        c.panel(x,50,panel,target+' target: native / mapped / random')
        x0=x+235;x1=x+615
        for tick in (0,20,40,60):c.line(linear(tick,0,70,x0,x1),100,linear(tick,0,70,x0,x1),340)
        for i,e in enumerate(entries):
            y=130+i*62;c.text(x+15,y+6,e['label'],size=21)
            if i==0:c.text(x+15,y+29,'Weaker native control',size=20,fill=SECONDARY)
            vals=e['targets'][target]
            marker(c,linear(vals['native'],0,70,x0,x1),y-7,'filled',BLUE,r=7)
            marker(c,linear(vals['mapped'],0,70,x0,x1),y+3,'filled',ORANGE,r=5)
            for j,value in enumerate(vals['random']):marker(c,linear(value,0,70,x0,x1),y+13+j*8,'open',GRAY,r=5)
        c.haxis(x0,363,x1-x0,0,70,(0,20,40,60),'Change vs clean (pp)')
    for x,label,color,kind in [(150,'Direct 35B learning',BLUE,'filled'),(465,'Mapped 4B direction',ORANGE,'filled'),(850,'Mapped random controls',GRAY,'open')]:
        marker(c,x,444,kind,color);c.text(x+18,451,label,size=21)
    for panel,target,x0 in (('A','A4',295),('B','C4',990)):
        c.text(x0,95,'Mapped/random points',size=20,fill=SECONDARY,anchor='middle')
        c.parts.append('<g id="transport-zoom-source-'+panel+'" data-target="'+target+'" data-inset="C">')
        c.rect(x0-10,105,30,235,fill='none',stroke=GRAY,sw=1.5)
        c.polyline([(x0+20,340),(x0+20,350),(720,350),(720,505),(715,520)],stroke=GRAY,width=2.2)
        c.parts.append('</g>')
    c.parts.append('<g id="transport-zoom-inset" data-min-pp="-1" data-max-pp="2">')
    c.rect(65,520,650,322,fill=WHITE,stroke=GRAY,sw=1.5)
    c.parts.append('</g>')
    c.panel(60,505,'C','Magnified mapped/random effects from A/B')
    x0,x1=315,675
    for tick in (-1,0,1,2):c.line(linear(tick,-1,2,x0,x1),530,linear(tick,-1,2,x0,x1),765,stroke=GRAY if tick==0 else GRID)
    for i,e in enumerate(entries):
        for j,target in enumerate(('A4','C4')):
            y=544+(i*2+j)*30;v=e['targets'][target]
            c.text(80,y+6,e['label']+' · '+target,size=20)
            marker(c,linear(v['mapped'],-1,2,x0,x1),y-8,'filled',ORANGE,r=5)
            for k,value in enumerate(v['random']):marker(c,linear(value,-1,2,x0,x1),y+3+k*10,'open',GRAY,r=4)
    c.haxis(x0,774,x1-x0,-1,2,(-1,0,1,2),'Change vs clean (pp)')
    c.panel(755,505,'D','Recovery: 4 properties × 2 wordings')
    c.text(785,548,'Contrast · space · transitions · marks',size=20,fill=SECONDARY)
    settings=g['p91']['settings'];profile=[]
    for i,(name,record)in enumerate(settings.items()):
        native=len(record['native_profile_cells']);mapped=len(record['profile_cells_passing']);y=580+i*60
        profile.append(dict(setting=name,native_cells=native,mapped_cells=mapped,transfer_verdict=record['transfer_verdict']))
        c.text(790,y+7,name.replace('x',' ×'),size=22)
        xa,xb=linear(native,0,8,1050,1290),linear(mapped,0,8,1050,1290)
        c.line(xb,y,xa,y,stroke=GRID,width=3);marker(c,xa,y-5,'filled',BLUE,r=7);marker(c,xb,y+5,'filled',ORANGE,r=5)
        c.text(1385,y+7,'%d / %d'%(native,mapped),size=20,anchor='end')
    c.text(1385,548,'Native / mapped',size=20,fill=SECONDARY,anchor='end')
    c.haxis(1050,738,240,0,8,(0,4,8),'Passing property cells / 8')
    c.text(785,823,'Target fitting: 18/18 arrangements per target (all 3 native runs).',size=20,fill=SECONDARY)
    return dict(id='F6',title='Native learning shifts preferences; mapped effects stay near zero',svg=c.finish(),
        data=dict(conditions=entries,property_recovery=profile),
        source_tables=['outputs/tables/intervention_fit.csv','outputs/tables/intervention_property_profiles.csv','outputs/tables/transport_settings.csv'],
        caption='A/B show target-probability shifts in 35B. Native learning fits a direction in 35B; the 4B direction and random source vectors are mapped into 35B. Boxed A/B points connect to magnifier C: the same mapped/random values on a −1 to 2 pp scale. D counts eight cells: contrast/space/transitions/marks × two wordings. A cell passes with all four scenes shifting as expected, mean shift ≥3 pp, and gain over random ≥3 pp. L19/L29 are layers; ×1/×3 are usual/triple norm limits.')


def training(results,inputs):
    c=Canvas(height=650,title='Training loss and saved checkpoint selection');groups=results['interventions']['groups'];data=[]
    for i,packet in enumerate(('p92','p93','p94')):
        x=60+i*460;group=inputs['groups'][packet];loss=group['training_losses'];curve=groups[packet]['training']['own5']
        selected=group.get('frozen_selection',{}).get('chosen_step',len(loss));best=curve['min_step']
        data.append(dict(packet=packet,losses=loss,selected_step=selected,best_step=best,selection=group['effective_training']['own5']['selection'],
                         verdict=groups[packet]['verdict']))
        c.panel(x,48,chr(65+i),packet.upper()+' · '+('best-loss step'if packet=='p94'else'final step'))
        px,py,pw,ph=x+85,118,320,305
        for tick in (.01,.1,1):
            yy=linear(math.log10(tick),-3,.35,py+ph,py);c.line(px,yy,px+pw,yy)
            c.text(px-12,yy+7,'%g'%tick,size=20,anchor='end',fill=SECONDARY)
        c.line(px,py,px,py+ph,stroke=SECONDARY)
        if i==0:c.text(px-67,py+ph/2,'Mean cross-entropy · log scale',size=21,anchor='middle',fill=SECONDARY,rotate=-90)
        points=[(linear(step,0,90,px,px+pw),linear(math.log10(value),-3,.35,py+ph,py))for step,value in enumerate(loss,1)]
        c.polyline(points,stroke=BLUE if packet=='p94'else GRAY,width=2.2)
        c.haxis(px,py+ph,pw,0,90,(0,30,60,90),'Training step')
        bx,by=points[best-1];sx,sy=points[selected-1]
        marker(c,bx,by,'open',INK,r=8);marker(c,sx,sy,'filled',BLUE,r=4)
        c.multiline(x+32,539,['Lowest loss: step %d'%best,'Saved vector: step %d'%selected,groups[packet]['verdict']],size=22,line_height=31)
    return dict(id='S2',title='Saving the final training step can discard a better-fitting direction',svg=c.finish(),data=dict(runs=data),
        source_tables=['outputs/tables/intervention_training_curves.csv','outputs/tables/intervention_fit.csv'],
        caption='Recorded own-five training-loss trajectories for packets 92–94. Hollow circles mark the minimum recorded training loss; filled centres mark the saved vector. Packets 92/93 saved the final step. Packet 94 saved the checkpoint with the lowest recorded training loss. The vertical axis uses a logarithmic scale.')


def build(results,models,stimuli,inputs):
    return [design(results,models,stimuli,inputs),learning(results),transport(results),training(results,inputs)]
