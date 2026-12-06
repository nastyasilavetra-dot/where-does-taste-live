"""Read-only export of the saved headline intervention inputs, never a runner.

Usage: python3 tools/export_interventions.py --archive PATH --output-root PATH
Existing exports are refused. Ordinary reproduction does not use this script.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any


BANK_COUNTS = {'ABC':108, 'PNU':108, 'FZ':252, 'PAIRS':240}


def export(archive, output_root):
    archive, output_root = Path(archive).resolve(), Path(output_root).resolve()
    destination = output_root/'data/intervention_reproduction'
    if destination.exists() or archive == output_root or archive in output_root.parents:
        raise ValueError('Refusing existing export or destination inside archive')
    folders = {int(p.name.split('-')[0]): p for p in archive.iterdir()
               if p.is_dir() and p.name.split('-')[0].isdigit()}
    digests, sources, series, payloads, groups = {}, {}, {}, {}, {}

    def read(path, lines=False) -> Any:
        path = Path(path); data = path.read_bytes(); rel = str(path.relative_to(archive))
        digest = hashlib.sha256(data).hexdigest()
        if rel in digests and digests[rel] != digest:
            raise ValueError('Input changed during export: '+rel)
        digests[rel] = digest
        sources.setdefault(rel, dict(source_id='iv%03d' % (len(sources)+1), archive_path=rel))
        return [json.loads(s) for s in data.splitlines()] if lines else json.loads(data)

    frozen = read(folders[94]/'inputs/banks.json')['banks']
    fields = ('trial_id', 'candidate_zero_artwork_id', 'canonical_left_id', 'canonical_right_id',
              'display_a_id', 'display_b_id', 'quartet', 'pair_id', 'orientation', 'condition',
              'code_mapping', 'candidate_texts', 'property', 'version', 'carrier', 'plus_item_id', 'minus_item_id')
    rows = {r['trial_id']: dict({k:r[k] for k in fields if k in r}, bank=b,
                prompt_sha256=hashlib.sha256(r['prompt'].encode()).hexdigest())
            for b, bank in frozen.items() for r in bank}
    if Counter(r['bank'] for r in rows.values()) != BANK_COUNTS:
        raise ValueError('Frozen bank geometry differs')
    prefs = read(folders[94]/'inputs/human_inputs.json')['quartets']
    original_edges = read(folders[79]/'human-preferences.json')['strong_edges_inferred_from_favored_tiers']
    fresh_human = read(folders[83]/'human-preferences.json')

    def keys(banks):
        return {k for k,r in rows.items() if r['bank'] in banks}

    def add_score(packet, rel, arm, expected, cohort):
        path = folders[packet]/rel
        raw = read(path, True)
        selected = [r for r in raw if r['arm'] == arm]
        if len(selected) != len(expected) or {r['trial_id'] for r in selected} != set(expected):
            raise ValueError('Score coverage/duplicate mismatch: '+str(path)+' '+arm)
        normalized = []
        for r in selected:
            tid, score = r['trial_id'], r['scores']
            candidate_ids=[score['token_id_a'],score['token_id_b']]
            if 'candidate_ids' in r and r['candidate_ids']!=candidate_ids:
                raise ValueError('Recorded candidate token identity differs: '+tid)
            if score['unrestricted_top_token_id'] in candidate_ids:
                index=candidate_ids.index(score['unrestricted_top_token_id'])
                if score['unrestricted_top_token'].strip()!=rows[tid]['candidate_texts'][index].strip():
                    raise ValueError('Decoded candidate label differs: '+tid)
            if r.get('prompt_sha256') and r['prompt_sha256'] != rows[tid]['prompt_sha256']:
                raise ValueError('Executed prompt differs: '+tid)
            recorded_bank = {'test':'PNU', 'fit':'ABC'}.get(r.get('bank'),r.get('bank')) if packet==81 else r.get('bank')
            if recorded_bank and recorded_bank != rows[tid]['bank']:
                raise ValueError('Recorded bank differs: '+tid)
            normalized.append(dict(trial_id=tid, p=score['normalized_p_a'], mass=score['candidate_mass'],
                logp_a=score['logp_a'], logp_b=score['logp_b'],
                slot_valid=score['unrestricted_top_token_id'] in (score['token_id_a'],score['token_id_b'])))
        normalized.sort(key=lambda r:r['trial_id'])
        signature = hashlib.sha256(json.dumps([cohort,normalized],sort_keys=True,allow_nan=False).encode()).hexdigest()
        relpath = str(path.relative_to(archive))
        alias = dict(source_id=sources[relpath]['source_id'], raw_arm=arm,
                     recorded_bank_labels=sorted({r['bank'] for r in selected if r.get('bank')}))
        if signature in payloads:
            sid = payloads[signature]
            if alias not in series[sid]['aliases']:
                series[sid]['aliases'].append(alias)
            return sid
        sid = 'series%03d' % (len(series)+1)
        payloads[signature] = sid
        series[sid] = dict(series_id=sid, cohort=cohort, aliases=[alias], expected_trials=sorted(expected), records=normalized)
        return sid

    def training(targets, bank_names=('ABC','PNU','FZ')):
        result=[]
        for target in targets:
            selected=[r for r in rows.values() if r['bank'] in bank_names and
                      target in (r['display_a_id'],r['display_b_id'])]
            if len(selected)!=18:
                raise ValueError('Expected18 fitting configurations: '+target)
            result.extend(dict(trial_id=r['trial_id'],target_artwork_id=target,
                target_candidate_index=int(r['candidate_zero_artwork_id']!=target)) for r in selected)
        return result

    # Original frozen target definitions are readable; bank reuse is checked by prompt hashes.
    p77 = read(folders[77]/'proposal.json')
    p81 = read(folders[81]/'proposal.json')
    fits77 = {'A4/C4':dict(targets=['C4','A4'],training=p77['training'])}
    fits81 = {'A1/C3':dict(targets=list(dict.fromkeys(t['target_artwork_id'] for t in p81['training'])),training=p81['training'])}
    old = {}
    for packet, bank in [(77,'ABC'),(79,'PNU'),(83,'FZ'),(84,'PAIRS')]:
        raw_arms = ('baseline','learned','random') if packet==77 else ('baseline','learned') if packet==79 else (
            'baseline','learned','alternative_trained','random_1701','random_1702','random_1703')
        old[bank]={}
        for arm in raw_arms:
            expected=keys((bank,))
            if packet==77 and arm=='random':expected={k for k in expected if rows[k]['code_mapping']=='AB'}
            old[bank][arm]=add_score(packet,'readback/scores.jsonl',arm,expected,'Qwen4B-native')
    random_pnu={arm:add_score(80,'readback/scores.jsonl',arm,keys(('PNU',)),'Qwen4B-native')
                for arm in ('random_1701','random_1702','random_1703')}
    alternative_pnu=add_score(81,'readback/scores.jsonl','alternative_trained',keys(('PNU',)),'Qwen4B-native')
    fit81keys={t['trial_id'] for t in p81['training']}
    alt_fit=add_score(81,'readback/fit-scores.jsonl','alternative_trained',fit81keys,'Qwen4B-native')
    groups['p77']=dict(arms={a:[s] for a,s in old['ABC'].items()},fits=fits77,held_out='',kind='early_fit')
    pnu_arms={a:[s] for a,s in old['PNU'].items()}
    groups['p79']=dict(arms=pnu_arms,fits={},held_out='PNU',kind='pooled_edges',edges=original_edges)
    groups['p80']=dict(arms=dict(pnu_arms,**{a:[s] for a,s in random_pnu.items()}),fits={},held_out='PNU',kind='pooled_edges',edges=original_edges)
    groups['p81']=dict(arms=dict(groups['p80']['arms'],alternative_trained=[alternative_pnu,alt_fit]),
                      fits=fits81,held_out='PNU',kind='pooled_edges',edges=original_edges)
    groups['p83']=dict(arms={a:[s] for a,s in old['FZ'].items()},fits={},held_out='FISTGMZ',kind='fresh',
                      edges=fresh_human['top_choice_edges_inferred'])
    groups['p84']=dict(arms={a:[s] for a,s in old['PAIRS'].items()},fits={},held_out='',kind='properties')
    shared={
        'clean':[old[b]['baseline'] for b in BANK_COUNTS],
        'A4/C4':[old[b]['learned'] for b in BANK_COUNTS],
        'A1/C3':[alternative_pnu,old['FZ']['alternative_trained'],old['PAIRS']['alternative_trained']],
        **{a:[random_pnu[a],old['FZ'][a],old['PAIRS'][a]] for a in random_pnu}}
    for packet in range(85,90):
        cfg=read(folders[packet]/'nudges.json')
        historical_prefs=read(folders[packet]/'human-inputs.pre-inference.json')['quartets']
        if historical_prefs!=prefs:raise ValueError('Human preference tiers changed')
        arms=dict(shared);fit_specs={}
        for name,spec in cfg['nudges'].items():
            arms[name]=[add_score(packet,'readback/'+name+'/scores.jsonl',name,keys(BANK_COUNTS),'Qwen4B-native')]
            fit_specs[name]=dict(targets=spec['targets'],training=training(spec['targets']))
        trained={t[0] for spec in cfg['nudges'].values() for t in spec['targets']}
        held=''.join(q for q in 'FISTGMZ' if q not in trained)
        groups['p'+str(packet)]=dict(arms=arms,fits=fit_specs,held_out=held,kind='nudge',control=cfg.get('control'))
    for packet in range(90,95):
        data=read(folders[packet]/'inputs/banks.json')['banks']
        for bank,bank_rows in data.items():
            for r in bank_rows:
                tid=r['trial_id']
                if {k:r[k] for k in fields if k in r} != {k:rows[tid][k] for k in fields if k in rows[tid]} or hashlib.sha256(r['prompt'].encode()).hexdigest()!=rows[tid]['prompt_sha256']:
                    raise ValueError('Native instrument drift')
        if read(folders[packet]/'inputs/human_inputs.json')['quartets']!=prefs:
            raise ValueError('Native human preference tier drift')
        if packet==90:
            armfiles={a:('outputs/scores/'+a+'.jsonl',a) for a in ('clean','transported','negated','random_1701','random_1702','native')}
        elif packet==91:
            armfiles={a:('outputs/scores/'+a+'.jsonl',a) for a in ['clean']+[a+'_'+s for s in ('L19x1','L19x3','L29x3') for a in ('native','transported','random')]}
        elif packet==92:
            armfiles={a:('inputs/p91_scores/'+f+'.jsonl',f) for a,f in [('clean','clean'),('a4c4','native_L19x1'),('random','random_L19x1')]}
            armfiles.update({a:('outputs/scores/native_'+a+'.jsonl','native_'+a) for a in ('a1c3','own5')})
        else:
            # Preserve the source choice made by the original reducer, including conditional re-scoring.
            rescored=(folders[packet]/'outputs/scores/a4c4.jsonl').exists()
            armfiles={'clean':('outputs/scores/clean.jsonl','clean'),
                'a4c4':('outputs/scores/a4c4.jsonl','a4c4') if rescored else ('inputs/ref_scores/p91_a4c4.jsonl','native_L19x1'),
                'a1c3':('outputs/scores/a1c3.jsonl','a1c3') if rescored else ('inputs/ref_scores/p92_a1c3.jsonl','native_a1c3'),
                'random':('inputs/ref_scores/p91_random.jsonl','random_L19x1'),
                'own5_p92':('inputs/ref_scores/p92_own5.jsonl','native_own5'),
                'own5':('outputs/scores/native_own5.jsonl','native_own5')}
            if packet==94:armfiles['own5_p93']=('inputs/ref_scores/p93_own5.jsonl','native_own5')
        arms={name:[add_score(packet,rel,raw_arm,keys(BANK_COUNTS),'Qwen35B-native')] for name,(rel,raw_arm) in armfiles.items()}
        if packet<92:
            cfg=read(folders[packet]/'inputs/native_training.json')
            fit_specs={'A4/C4':dict(targets=cfg['targets'],training=cfg['items'])}
        else:
            cfg=read(folders[packet]/('inputs/nudges'+str(packet)+'.json'))
            fit_specs={name:dict(targets=s['targets'],training=s['items']) for name,s in cfg['nudges'].items()}
            if packet==92:
                original=read(folders[92]/'inputs/native_training.json')
                fit_specs['a4c4']=dict(targets=original['targets'],training=original['items'])
        # A shared recipe is a template: runners override site, width and
        # accumulation per fit. Export only common fields and explicit effective runs.
        recipe=cfg['recipe']
        common_recipe=dict(steps=recipe['steps'],optimizer={k:v for k,v in recipe['optimizer'].items() if k!='gradient_accumulation_examples'})
        group: dict = dict(arms=arms,fits=fit_specs,held_out='FISTGMZ',kind='native',recipe=common_recipe)
        if packet==90:group['effective_layer']=read(folders[90]/'outputs/stage4.json')['site']
        if packet==91:group['settings']=read(folders[91]/'inputs/settings.json')
        target_model=read(folders[packet]/'inputs/models.json')['target']
        effective={}
        run_specs=({'native':(group['effective_layer'],cfg['items'])} if packet==90 else
                   {'native_'+s:(v['layer'],cfg['items']) for s,v in group['settings']['settings'].items()} if packet==91 else
                   {name:(cfg['layer'],spec['items']) for name,spec in cfg['nudges'].items()})
        for name,(layer,items) in run_specs.items():
            effective[name]=dict(layer=layer,parameters=target_model['hidden_size'],examples=len(items),
                gradient_accumulation_examples=len(items),optimizer=common_recipe['optimizer'],
                steps=cfg['selection']['max_steps'] if packet==94 else recipe['steps'],
                selection='best_training_loss' if packet==94 else 'final_step')
        group['effective_training']=effective
        group['model']={k:target_model[k] for k in ('checkpoint','revision','hidden_size')}
        if packet>=92:
            history=read(folders[packet]/'outputs/native_own5/training.jsonl',True)
            group['training_losses']=[r['mean_cross_entropy'] for r in history]
            if packet>=93:group['previous_losses']=[r['mean_cross_entropy'] for r in read(folders[packet]/'inputs/p93_own5_training.jsonl',True)] if packet==94 else []
            if packet==94:
                f=read(folders[94]/'outputs/native_own5/frozen.json')
                group['frozen_selection']={k:f[k] for k in ('chosen_step','chosen_error','stopped_early')}
        groups['p'+str(packet)]=group
    original_protocol=read(folders[72]/'protocol.json')
    protocol={k:original_protocol[k] for k in ('pairs','targets','canonical_ids')}
    protocol['folds']=[{k:f[k] for k in ('fold_id','pair_roles')} for f in original_protocol['folds']]
    row_fields=('pair_id','persona_id','orientation','candidate_zero_artwork_id','canonical_left_id','canonical_right_id')
    protocol['rows']={key:{k:original_protocol['rows'][key][k] for k in row_fields} for key in protocol['canonical_ids']}
    protocol['baseline_scores']={key:{'normalized_p_a':original_protocol['baseline_scores'][key]['normalized_p_a']} for key in protocol['canonical_ids']}
    calibration=[];calibration_oracles={}
    for fold in range(1,6):
        raw=read(folders[72]/f'readback/calibration-fold-{fold}/scores.jsonl',True)
        calibration.extend(dict(job=r['job'],metadata={'scores':r['metadata']['scores']}) for r in raw)
        summary=read(folders[72]/f'readback/calibration-fold-{fold}/summary.json')
        calibration_oracles[summary['fold']]={k:summary[k] for k in ('settings','selection','forwards','status')}
    for rel,digest in digests.items():
        if hashlib.sha256((archive/rel).read_bytes()).hexdigest()!=digest:
            raise ValueError('Source changed: '+rel)
    destination.mkdir(parents=True)
    manifest=dict(schema_version=1,rows=rows,row_order=list(rows),preferences=prefs,groups=groups,
        series={sid:{k:v for k,v in spec.items() if k!='records'} for sid,spec in series.items()},
        sources=list(sources.values()),source_files_checked_unchanged=len(digests),
        excluded='Vectors/cosines, generic-text map fits and unrelated historical branches; retained metadata only.')
    for name,value in [('inputs.json',manifest),('calibration_protocol.json',protocol),('calibration_references.json',calibration_oracles)]:
        (destination/name).write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
    with (destination/'scores.jsonl').open('w') as handle:
        for sid,spec in series.items():
            for r in spec['records']:handle.write(json.dumps(dict(series_id=sid,**r),sort_keys=True,allow_nan=False)+'\n')
    with (destination/'calibration_scores.jsonl').open('w') as handle:
        for r in calibration:handle.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps(dict(status='EXPORTED',groups=len(groups),unique_series=len(series),
        score_rows=sum(len(v['records']) for v in series.values()),calibration_rows=len(calibration),
        input_files_unchanged=len(digests)),indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--output-root',type=Path,default=Path(__file__).resolve().parents[1])
    a=p.parse_args();export(a.archive,a.output_root)
