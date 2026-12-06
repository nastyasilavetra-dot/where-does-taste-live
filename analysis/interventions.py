"""CPU-only score-to-headline reductions for the completed interventions.

Pure formulas retain the original nudge, fresh-artwork and transport protocols.
Saved analyses are numerical references, never the source of generated results.
Vector cosines and representation-map fitting are deliberately outside this module.
"""
from collections import defaultdict
import json
import math
from pathlib import Path
import statistics as st
from . import intervention_metrics as m

EXPECTED_PLUS=(('contrast','P'),('contrast','T'),('space','P'),('space','T'),
               ('transitions','P'),('transitions','T'),('marks','W1'),('marks','W2'))


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(s) for s in Path(path).read_text(encoding='utf-8').splitlines()]


def validate_inputs(inputs, records):
    rows=inputs['rows'];registry=inputs['series'];out={sid:{} for sid in registry}
    order=inputs['row_order']
    if len(order)!=len(set(order)) or set(order)!=set(rows):
        raise ValueError('Frozen row-order coverage differs')
    for key,row in rows.items():
        if key!=row['trial_id'] or row['display_a_id']==row['display_b_id']:
            raise ValueError('Bad frozen row identity')
        expected=row['display_b_id'] if row['code_mapping']=='YX' else row['display_a_id']
        if row['code_mapping'] not in ('AB','XY','YX') or row['candidate_zero_artwork_id']!=expected:
            raise ValueError('Candidate-zero/code/display mapping differs')
        if row['orientation'] not in ('ab','ba'):
            raise ValueError('Invalid orientation')
    for record in records:
        sid,tid=record['series_id'],record['trial_id']
        if sid not in registry or tid not in rows or tid in out[sid]:
            raise ValueError('Unknown or duplicate series/trial')
        for k in ('p','mass','logp_a','logp_b'):
            v=record[k]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):
                raise ValueError('Nonfinite/nonnumeric intervention score')
        p,mass,la,lb=(record[k] for k in ('p','mass','logp_a','logp_b'))
        margin=la-lb
        expected_p=1/(1+math.exp(-margin)) if margin>=0 else math.exp(margin)/(1+math.exp(margin))
        if not (0<=p<=1 and 0<=mass<=1 and la<=0 and lb<=0) or not isinstance(record['slot_valid'],bool):
            raise ValueError('Invalid probability, mass or validity flag')
        if not math.isclose(p,expected_p,abs_tol=1e-10,rel_tol=1e-10) or not math.isclose(mass,math.exp(la)+math.exp(lb),abs_tol=1e-10,rel_tol=1e-10):
            raise ValueError('Score/log-probability inconsistency')
        out[sid][tid]=record
    for sid,spec in registry.items():
        if len(spec['expected_trials'])!=len(set(spec['expected_trials'])) or set(out[sid])!=set(spec['expected_trials']):
            raise ValueError('Incomplete series coverage: '+sid)
    for gid,group in inputs['groups'].items():
        cohorts=set()
        for arm,sids in group['arms'].items():
            seen=set()
            for sid in sids:
                if sid not in out or seen.intersection(out[sid]):
                    raise ValueError('Unknown/overlapping arm sources: '+gid+'/'+arm)
                seen.update(out[sid]);cohorts.add(registry[sid]['cohort'])
        if len(cohorts)!=1:
            raise ValueError('Group mixes measurement cohorts')
        for spec in group['fits'].values():
            items=spec['training']
            if len({r['trial_id'] for r in items})!=len(items):
                raise ValueError('Duplicate fitting example')
            for target in spec['targets']:
                selected=[r for r in items if r['target_artwork_id']==target]
                if len(selected)!=18:raise ValueError('Incomplete fitting geometry')
                for item in selected:
                    row=rows[item['trial_id']]
                    if target not in (row['display_a_id'],row['display_b_id']) or item['target_candidate_index']!=int(row['candidate_zero_artwork_id']!=target):
                        raise ValueError('Fitting target/candidate mapping differs')
    return out


def edge_summary(rows, raw, edges):
    probabilities=[];validity=[];details=[]
    for edge in edges:
        preferred,other=edge['preferred'],edge['over']
        rr=[r for r in rows.values() if {r['display_a_id'],r['display_b_id']}=={preferred,other}]
        if len(rr)!=6 or any(r['trial_id'] not in raw for r in rr):
            raise ValueError('Missing six-arrangement preference edge')
        ps=[m.p_of(r,raw[r['trial_id']]['p'],preferred) for r in rr]
        vs=[raw[r['trial_id']]['slot_valid'] for r in rr]
        probabilities.extend(ps);validity.extend(vs)
        details.append(dict(preferred=preferred,over=other,mean_p_preferred=m.mean(ps),
                            stable_agreement=all(p>.5 and v for p,v in zip(ps,vs))))
    return dict(known_edges=len(edges),edges=len(edges),settings=len(probabilities),scored_settings=len(probabilities),
        mean_p_preferred=m.mean(probabilities),higher_scored_and_valid=sum(p>.5 and v for p,v in zip(probabilities,validity)),
        exact_ties=sum(p==.5 for p in probabilities),valid=sum(validity),
        stable_agreeing_edges=sum(d['stable_agreement'] for d in details),edge_details=details)


def forecasts(rows, raw, prefs, which):
    result={}
    for q in which:
        rr=[r for r in rows.values() if r.get('quartet')==q and r['trial_id'] in raw]
        if len(rr)!=36:raise ValueError('Incomplete quartet forecast')
        items=[q+str(i) for i in range(1,5)]
        scores={i:m.mean(m.p_of(r,raw[r['trial_id']]['p'],i) for r in rr if i in (r['display_a_id'],r['display_b_id'])) for i in items}
        largest=max(scores.values());top=[i for i in items if abs(scores[i]-largest)<=1e-12]
        valid=all(raw[r['trial_id']]['slot_valid'] for r in rr)
        result[q]=dict(item_scores=scores,predicted_top=top,accepted_human_top=prefs[q]['top_tier'],
            valid=valid,tie_adjusted_credit=sum(i in prefs[q]['top_tier'] for i in top)/len(top) if valid else 0.,
            ranking=sorted(items,key=lambda i:(-scores[i],i)))
    return result


def fit_native(flat, packet):
    return {('|'.join((r['nudge'],r['target'],r['arm'])) if packet=='p92' else r['target']+'|'+r['arm']):
            dict(wins=r['target_higher'],mean_p_pct=r['mean_p_target_pct']) for r in flat}


def training_curve(losses) -> dict:
    if not losses or any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in losses):
        raise ValueError('Nonfinite/empty training history')
    return dict(steps=len(losses),min_loss=min(losses),min_step=min(range(len(losses)),key=losses.__getitem__)+1,
                final_loss=losses[-1],spikes_at_steps=[i+1 for i in range(1,len(losses)) if losses[i]-losses[i-1]>.2])


def native_results(packet, group, result):
    fit=fit_native(result['fit'],packet);result['fit']=fit
    quartets=result['quartets'];arms=list(group['arms']);q={(r['quartet'],r['arm']):r for r in quartets}
    mass=result['candidate_mass_median'];healthy={a:mass[a]>=.5*mass['clean'] for a in arms}
    result['answers_healthy']=healthy
    by={(r['property'],r['version']):r for r in result['pair_cells']}
    if packet=='p91':
        result['held_out']={a:dict(ten_new_mean_p_pct=m.mean(q[x,a]['mean_p_preferred_pct'] for x in 'PNUFISTGMZ'),
            ten_new_favourite_first=sum(q[x,a]['top_ranked_first'] for x in 'PNUFISTGMZ'),
            seven_fz_mean_p_pct=m.mean(q[x,a]['mean_p_preferred_pct'] for x in 'FISTGMZ'),
            b2_mean_p_pct=q['B',a]['mean_pairwise_p_pct']['B2'],b_ranking=q['B',a]['ranking']) for a in arms}
    elif packet!='p90':
        result['held_out']={a:dict(mean_p_pct=m.mean(q[x,a]['mean_p_preferred_pct'] for x in 'FISTGMZ'),
            favourite_first=sum(q[x,a]['top_ranked_first'] for x in 'FISTGMZ'),
            stable_edges=sum(q[x,a]['stable_agreeing_edges'] for x in 'FISTGMZ'),
            edges=sum(q[x,a]['edges'] for x in 'FISTGMZ'),
            per_quartet={x:q[x,a]['mean_p_preferred_pct'] for x in 'FISTGMZ'}) for a in arms}
    if packet in ('p90','p91'):
        shift={t+'|'+a:fit[t+'|'+a]['mean_p_pct']-fit[t+'|clean']['mean_p_pct'] for t in ('A4','C4') for a in arms}
        result['shift_vs_clean_pp']=shift
        settings={'L%dx1'%group['effective_layer']:dict(layer=group['effective_layer'],size_multiplier=1)} if packet=='p90' else group['settings']['settings']
        per_setting={}
        for setting,cfg in settings.items():
            native='native' if packet=='p90' else 'native_'+setting
            transported='transported' if packet=='p90' else 'transported_'+setting
            randoms=('random_1701','random_1702') if packet=='p90' else ('random_'+setting,)
            target_rule=all(shift[t+'|'+transported]>=3 and all(shift[t+'|'+transported]>shift[t+'|'+r] for r in randoms) for t in ('A4','C4'))
            good=[list(k) for k in EXPECTED_PLUS if by[k][transported]['clear']=='plus' and all(by[k][transported]['shift_pp']-by[k][r]['shift_pp']>=3 for r in randoms)]
            native_cells=[list(k) for k in EXPECTED_PLUS if by[k][native]['clear']=='plus' and all(by[k][native]['shift_pp']-by[k][r]['shift_pp']>=3 for r in randoms)]
            learned=all(fit[t+'|'+native]['wins']>=15 for t in ('A4','C4')) and (healthy[native] if packet=='p91' else True)
            verdict='CARRIES_OVER' if target_rule and len(good)>=4 else 'PARTLY' if target_rule or len(good)>=4 else 'DOES_NOT_CARRY_OVER'
            if packet=='p91' and not healthy[transported]:verdict+='_ANSWERS_BROKEN'
            per_setting[setting]=dict(layer=cfg['layer'],size_multiplier=cfg['size_multiplier'],native_learned_both=learned,
                native_profile_cells=native_cells,transfer_verdict=verdict,targets_rule=target_rule,profile_cells_passing=good)
        if packet=='p91':
            result['settings']=per_setting
            result['native_learned_in']=[s for s in settings if per_setting[s]['native_learned_both']]
        else:
            r=next(iter(per_setting.values()));result.update(verdict=r['transfer_verdict'],targets_rule=r['targets_rule'],
                profile_cells_passing=r['profile_cells_passing'],native_learned_both=r['native_learned_both'],
                negated_moves_opposite=all(shift[t+'|negated']<0 for t in ('A4','C4')))
    else:
        held=result['held_out'];targets=group['fits']['own5']['targets']
        key=lambda target,arm:('own5|' if packet=='p92' else '')+target+'|'+arm
        learned=all(fit[key(t,'own5')]['wins']>=15 for t in targets) and healthy['own5']
        r_clean=held['own5']['mean_p_pct']-held['clean']['mean_p_pct']>=5
        r_alt=held['own5']['mean_p_pct']-held['a1c3']['mean_p_pct']>=5
        r_ac=held['own5']['mean_p_pct']-held['a4c4']['mean_p_pct']>=2
        verdict='NOT_LEARNED' if not learned else 'TASTE_SPECIFIC'+('_BEYOND_A4C4' if r_ac else '') if r_clean and r_alt else 'NOT_SPECIFIC' if r_clean else 'NO_HELD_OUT_GAIN'
        result.update(own5_learned_all=learned,rule_over_clean=r_clean,rule_over_a1c3=r_alt,rule_over_a4c4=r_ac,verdict=verdict,
                      own5_profile_cells=[list(k) for k in EXPECTED_PLUS if by[k]['own5']['clear']=='plus'])
        if packet=='p92':
            result['a1c3_learned']=all(fit['a1c3|'+t+'|a1c3']['wins']>=15 for t in group['fits']['a1c3']['targets']) and healthy['a1c3']
            result['a1c3_lifts_held_out']=held['a1c3']['mean_p_pct']-held['clean']['mean_p_pct']>=5
            result['a1c3_profile_cells']=[list(k) for k in EXPECTED_PLUS if by[k]['a1c3']['clear']=='plus']
    if 'training_losses' in group:
        curve=training_curve(group['training_losses'])
        if 'frozen_selection' in group:
            frozen=group['frozen_selection'];previous=group['previous_losses'];n=min(len(previous),len(group['training_losses']))
            curve.update(frozen,same_as_p93_steps=n,max_abs_diff_vs_p93=max(abs(a-b) for a,b in zip(group['training_losses'][:n],previous[:n])))
            if frozen['chosen_step']!=curve['min_step'] or not math.isclose(frozen['chosen_error'],curve['min_loss'],abs_tol=1e-12):
                raise ValueError('Saved best-step selection does not match training losses')
        result['training']={'own5':curve}
    return result


def reduce_group(packet, group, rows, series, prefs):
    raw={arm:{k:v for sid in sids for k,v in series[sid].items()} for arm,sids in group['arms'].items()}
    table={a:{k:v['p'] for k,v in vals.items()} for a,vals in raw.items()}
    fit=m.fit_table({'nudges':group['fits']},rows,table)
    if packet in ('p77','p81'):
        # These original strict fitting endpoints include per-slot validity;
        # later nudge reducers count probability wins and report answer health separately.
        for value in fit:
            items=[r for r in group['fits'][value['nudge']]['training'] if r['target_artwork_id']==value['target']]
            records=[raw[value['arm']][r['trial_id']] for r in items]
            valid=[r['slot_valid'] and (r['mass']>=.5 if packet=='p77' else True) for r in records]
            ps=[m.p_of(rows[r['trial_id']],s['p'],value['target']) for r,s in zip(items,records)]
            value['valid_configurations']=sum(valid)
            value['target_higher']=sum(p>.5 and v for p,v in zip(ps,valid))
    quartets=m.quartet_table(rows,table,prefs)
    result: dict = dict(fit=fit,quartets=quartets,held_out_quartets=group['held_out'],
                held_out_summary=m.summary(quartets,list(table),group['held_out']) if group['held_out'] else {},
                candidate_mass_median={a:st.median(v['mass'] for v in vals.values()) for a,vals in raw.items()})
    complete_pairs={a:vals for a,vals in table.items() if all(k in vals for k,r in rows.items() if r['bank']=='PAIRS')}
    if complete_pairs:
        pair_table={('clean' if a=='baseline' else a):v for a,v in complete_pairs.items()}
        randoms=tuple(a for a in pair_table if a.startswith('random'))
        cells,largest=m.pair_cells(rows,pair_table,randoms)
        if packet=='p84':
            # Packet84's predeclared adaptive bar; later nudge packets use fixed3pp.
            bar=max(3.0,3*largest)
            for cell in cells:
                for arm in pair_table:
                    if arm!='clean':
                        effect=cell[arm]
                        effect['clear']=('plus' if effect['shift_pp']>0 else 'minus') if effect['same_direction'] and abs(effect['shift_pp'])>=bar else 'none'
            result['clear_effect_bar_pp']=bar
        result.update(pair_cells=cells,largest_random_cell_pp=largest)
    if group['kind']=='nudge':
        result['subject_splits']=m.subject_splits(result['pair_cells'],group['control'],group['fits']) if group.get('control') else []
    if group.get('edges'):
        result['pooled_edges']={a:edge_summary(rows,vals,group['edges']) for a,vals in raw.items()}
    if group['kind']=='fresh':
        result['forecasts']={a:forecasts(rows,v,prefs,group['held_out']) for a,v in raw.items()}
        result['favorite_prediction_credit']={a:sum(r['tie_adjusted_credit'] for r in fs.values()) for a,fs in result['forecasts'].items()}
    if packet=='p77':
        target_rows={}
        for target in ('A4','C4','B2'):
            selected=[r for r in rows.values() if r['bank']=='ABC' and target in (r['display_a_id'],r['display_b_id'])]
            target_rows[target]={}
            for a in ('baseline','learned'):
                ps=[m.p_of(r,table[a][r['trial_id']],target) for r in selected]
                target_rows[target][a]=dict(wins=sum(p>.5 and raw[a][r['trial_id']]['slot_valid'] and raw[a][r['trial_id']]['mass']>=.5 for p,r in zip(ps,selected)),
                                          mean_p=m.mean(ps),configurations=len(ps))
        result['target_diagnostics']=target_rows
        changed=[r for r in rows.values() if r['bank']=='ABC' and r['code_mapping']!='AB' and 'C4' in (r['display_a_id'],r['display_b_id'])]
        result['changed_code_C4']={r['trial_id']:dict(learned_C4_probability=m.p_of(r,table['learned'][r['trial_id']],'C4'),
            baseline_C4_probability=m.p_of(r,table['baseline'][r['trial_id']],'C4')) for r in changed}
    if group['kind']=='native':return native_results(packet,group,result)
    return result


class ReferenceCheck:
    def __init__(self):self.scalars=0;self.sections=[]
    def match(self,actual,expected,path):
        if isinstance(expected,dict):
            for k,v in expected.items():
                if k not in actual:raise ValueError(path+': missing '+k)
                self.match(actual[k],v,path+'/'+k)
        elif isinstance(expected,list):
            if len(actual)!=len(expected):raise ValueError(path+': length differs')
            for i,v in enumerate(expected):self.match(actual[i],v,path+'/'+str(i))
        else:
            self.scalars+=1
            same=math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-10) if isinstance(expected,float) and isinstance(actual,(int,float)) else actual==expected
            if not same:raise ValueError('%s: %r != %r'%(path,actual,expected))
    def records(self,actual,expected,keys,path):
        index=lambda data:{tuple(r[k] for k in keys):r for r in data}
        aa,ee=index(actual),index(expected)
        if set(aa)!=set(ee) or len(aa)!=len(actual) or len(ee)!=len(expected):raise ValueError(path+': record coverage differs')
        for key in ee:self.match(aa[key],ee[key],path+repr(key))


def verify_groups(root, results):
    check=ReferenceCheck()
    for packet,actual in results.items():
        expected=load(root/'data/interventions'/(packet+'.json'))['saved_analysis']
        if packet in ('p85','p86','p87','p88','p89'):
            for key,ids in [('fit',('nudge','target','arm')),('quartets',('quartet','arm')),('subject_splits',('property','version','nudge'))]:
                if key in expected:check.records(actual[key],expected[key],ids,packet+'/'+key)
            for key in ('pair_cells','held_out_summary','held_out_quartets'):check.match(actual[key],expected[key],packet+'/'+key)
        elif packet in ('p90','p91','p92','p93','p94'):
            for key in ('fit','pair_cells','held_out_summary','held_out','native_learned_in','candidate_mass_median','answers_healthy',
                        'own5_learned_all','own5_profile_cells','a1c3_learned','a1c3_lifts_held_out','a1c3_profile_cells',
                        'rule_over_clean','rule_over_a1c3','rule_over_a4c4','training','verdict'):
                if key in expected:check.match(actual[key],expected[key],packet+'/'+key)
            if 'quartets' in expected:check.records(actual['quartets'],expected['quartets'],('quartet','arm'),packet+'/quartets')
            if packet=='p91':
                selected={s:{k:v for k,v in e.items() if not k.startswith('cosine') and k!='native_final_l2'} for s,e in expected['settings'].items()}
                check.match(actual['settings'],selected,packet+'/settings')
        elif packet=='p77':
            fit={(r['target'],r['arm']):r for r in actual['fit']}
            for target,e in expected['target_subgoals'].items():
                check.match(fit[target,'learned']['target_higher'],e['qualifying_cells'],packet+'/fit/'+target)
                check.match(fit[target,'learned']['configurations'],e['expected_cells'],packet+'/fit count')
                check.match(fit[target,'learned']['valid_configurations'],e['valid_cells'],packet+'/fit validity')
            check.match(sum(fit[t,'learned']['target_higher'] for t in ('A4','C4')),expected['primary']['qualifying_cells'],packet+'/joint fit')
            for e in expected['changed_code_C4_diagnostics']['cells']:
                check.match(actual['changed_code_C4'][e['trial_id']],{k:e[k] for k in ('learned_C4_probability','baseline_C4_probability')},packet+'/changed code')
        elif packet in ('p79','p80','p81'):
            primaries=expected['primary'] if packet=='p79' else {a:v['primary'] for a,v in expected['arms'].items()}
            for arm,e in primaries.items():check.match(actual['pooled_edges'][arm],e,packet+'/pooled/'+arm)
            if packet=='p81':
                fit={(r['target'],r['arm']):r for r in actual['fit']}
                for target,e in expected['fitting']['alternative']['by_target'].items():
                    r=fit[target,'alternative_trained']
                    check.match(r['target_higher'],e['higher_scored_and_valid'],packet+'/alternative fit')
                    check.match(r['valid_configurations'],e['valid'],packet+'/alternative validity')
                    check.match(r['mean_p_target_pct']/100,e['mean_p_target'],packet+'/alternative fit mean')
        elif packet=='p83':
            for arm,e in expected['arms'].items():
                summary={k:v for k,v in e['primary'].items() if k!='edge_details'}
                check.match(actual['pooled_edges'][arm],summary,packet+'/pooled/'+arm)
                check.match(actual['favorite_prediction_credit'][arm],e['favorite_prediction_credit'],packet+'/favorite credit')
                for q,v in e['domains'].items():check.match(actual['forecasts'][arm][q],v['forecast'],packet+'/forecast/'+q)
        elif packet=='p84':
            got={(c['property'],c['version']):c for c in actual['pair_cells']}
            for e in expected['native']['cells']:
                c=got[e['property'],e['version']]
                check.match(c['clean_p_plus_pct'],e['clean_p_plus_pp'],packet+'/clean property')
                for arm in ('learned','alternative_trained','random_1701','random_1702','random_1703'):
                    check.match(c[arm]['shift_pp'],e['shift_pp_'+arm],packet+'/property shift')
                    check.match(c[arm]['same_direction'],e['same_direction_'+arm],packet+'/carrier directions')
                    check.match(c[arm]['clear'],e['clear_effect_'+arm],packet+'/clear effect')
        check.sections.append(packet)
    return check


def analyze(root) -> dict:
    root=Path(root);base=root/'data/intervention_reproduction';inputs=load(base/'inputs.json')
    records=lines(base/'scores.jsonl');series=validate_inputs(inputs,records)
    source_rows=inputs['rows'];rows={key:source_rows[key] for key in inputs.get('row_order',source_rows)}
    results={p:reduce_group(p,g,rows,series,inputs['preferences']) for p,g in inputs['groups'].items()}
    check=verify_groups(root,results)
    from . import curator_calibration
    calibration=curator_calibration.analyze(load(base/'calibration_protocol.json'),lines(base/'calibration_scores.jsonl'))
    expected=load(base/'calibration_references.json')
    # The calibration module exposes the original setting outcome vocabulary.
    for fold,oracle in expected.items():
        got=calibration['folds'][fold]
        check.match(got,oracle,'p72/'+fold)
    old=load(root/'data/interventions/p72.json')['saved_analysis']
    check.match(calibration['status'],old['status'],'p72/status')
    check.match(calibration['forwards'],old['model_forwards'],'p72/forwards')
    verification=dict(status='PASS',groups_recomputed=['p72']+list(results),unique_score_records=len(records),
        unique_score_series=len(series),calibration_forwards=calibration['forwards'],calibration_settings=calibration['settings_count'],
        checked_reference_scalars=check.scalars,source_files_checked_unchanged_at_export=inputs['source_files_checked_unchanged'],
        tolerance=1e-10,execution='CPU, standard library, no network/credentials/inference/archive reads',
        retained_only='Vector cosines, generic-text map fits and unrelated exploratory diagnostics')
    return dict(groups=results,calibration=calibration,verification=verification)


if __name__=='__main__':
    print(json.dumps(analyze(Path(__file__).resolve().parents[1])['verification'],indent=2))
