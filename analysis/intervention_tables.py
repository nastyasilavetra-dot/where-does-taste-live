"""Tidy figure inputs and a short readout from recomputed intervention results."""


def tables(recomputed, inputs):
    out={name:[] for name in ('intervention_fit','intervention_property_profiles','intervention_held_out',
        'intervention_quartets','transport_settings','intervention_training_curves','curator_calibration_settings')}
    for packet,result in recomputed['groups'].items():
        group=inputs['groups'][packet]
        if isinstance(result['fit'],list):
            out['intervention_fit'].extend(dict(packet=packet,**r) for r in result['fit'])
        else:
            for key,fit in result['fit'].items():
                parts=key.split('|')
                setting,target,arm=parts if len(parts)==3 else (next(iter(group['fits'])),*parts)
                out['intervention_fit'].append(dict(packet=packet,nudge=setting,target=target,arm=arm,
                    configurations=18,target_higher=fit['wins'],mean_p_target_pct=fit['mean_p_pct']))
        for cell in result.get('pair_cells',[]):
            for arm,effect in cell.items():
                if isinstance(effect,dict) and 'shift_pp' in effect:
                    out['intervention_property_profiles'].append(dict(packet=packet,property=cell['property'],
                        version=cell['version'],arm=arm,clean_p_plus_pct=cell['clean_p_plus_pct'],
                        shift_pp=effect['shift_pp'],clear=effect['clear'],same_direction=effect['same_direction'],
                        **{carrier+'_shift_pp':value for carrier,value in effect['by_carrier'].items()}))
        for arm,summary in result.get('held_out_summary',{}).items():
            out['intervention_held_out'].append(dict(packet=packet,arm=arm,
                evaluation_quartets=group['held_out'],aggregation='equal_quartet',
                primary_in_original=group['kind'] not in ('pooled_edges','fresh') and packet not in ('p90','p91'),**summary))
        for arm,summary in result.get('pooled_edges',{}).items():
            out['intervention_held_out'].append(dict(packet=packet,arm=arm,
                evaluation_quartets=group['held_out'],aggregation='pooled_preference_edges',primary_in_original=True,
                quartets=len(group['held_out']),mean_p_preferred_pct=summary['mean_p_preferred']*100,
                edges=summary['edges'],stable_agreeing_edges=summary['stable_agreeing_edges'],
                higher_scored_and_valid=summary['higher_scored_and_valid'],scored_settings=summary['scored_settings'],
                favorite_prediction_credit=result.get('favorite_prediction_credit',{}).get(arm)))
        if packet=='p91':
            for arm,r in result['held_out'].items():
                out['intervention_held_out'].append(dict(packet=packet,arm=arm,
                    evaluation_quartets='PNUFISTGMZ',aggregation='equal_quartet',primary_in_original=True,
                    quartets=10,mean_p_preferred_pct=r['ten_new_mean_p_pct'],top_ranked_first=r['ten_new_favourite_first']))
        for row in result['quartets']:
            out['intervention_quartets'].append(dict(packet=packet,**row))
        if packet=='p90':
            out['transport_settings'].append(dict(packet=packet,setting='original',layer=group['effective_layer'],
                size_multiplier=1,transfer_verdict=result['verdict'],native_learned_both=result['native_learned_both'],
                targets_rule=result['targets_rule'],profile_cells_passing=result['profile_cells_passing']))
        if packet=='p91':
            out['transport_settings'].extend(dict(packet=packet,setting=s,**v) for s,v in result['settings'].items())
        if 'training_losses' in group:
            selected=group.get('frozen_selection',{}).get('chosen_step',len(group['training_losses']))
            minimum=result['training']['own5']['min_step']
            lr=group['recipe']['optimizer']['learning_rate']
            for step,loss in enumerate(group['training_losses'],1):
                out['intervention_training_curves'].append(dict(packet=packet,arm='own5',step=step,
                    mean_cross_entropy=loss,learning_rate=lr,selected_step=step==selected,
                    minimum_training_loss=step==minimum,selection='best_training_loss' if packet=='p94' else 'final_step'))
    for fold,data in recomputed['calibration']['folds'].items():
        for setting in data['settings']:
            out['curator_calibration_settings'].append(dict(packet='p72',fold=fold,block=setting['block'],site=setting['site'],
                alpha=setting['alpha'],qualifies_both=setting['qualifies_both'],
                **{arm+'_'+key:setting[arm][key] for arm in ('plus','minus') for key in ('S','A','valid','pairs','gain_sum','target_energy')}))
    return out


def numeric_index(recomputed):
    out=[]
    def walk(packet,value,path):
        if isinstance(value,dict):
            for k,v in value.items():walk(packet,v,path+'/'+k)
        elif isinstance(value,list):
            for i,v in enumerate(value):walk(packet,v,path+'/'+str(i))
        elif isinstance(value,(int,float,bool)):
            out.append(dict(packet=packet,field=path,value=value,origin='recomputed_from_scores'))
    for packet,result in recomputed['groups'].items():
        for key in ('fit','held_out','held_out_summary','target_diagnostics','candidate_mass_median',
                    'own5_learned_all','rule_over_clean','rule_over_a1c3','rule_over_a4c4'):
            if key in result:walk(packet,result[key],'/'+key)
    for key in ('settings_count','forwards','qualifying_settings'):
        walk('p72',recomputed['calibration'][key],'/'+key)
    return out


def readout(recomputed):
    groups=recomputed['groups'];v=recomputed['verification'];p94=groups['p94'];p77=groups['p77']
    text=['WHERE DOES TASTE LIVE? — headline intervention recalculation','',
        'PASS: %d distinct saved score rows and %d calibration forwards; no model execution.' % (v['unique_score_records'],v['calibration_forwards']),
        'Covered milestones: '+', '.join(v['groups_recomputed']),
        '%d numerical/reference fields agree within absolute/relative 1e-10.' % v['checked_reference_scalars'],'',
        'CURATOR CALIBRATION: %d settings; %d qualify; %s.' % (recomputed['calibration']['settings_count'],recomputed['calibration']['qualifying_settings'],recomputed['calibration']['status']),
        'QWEN4B ORIGINAL TARGETS: A4 %d/18, C4 %d/18.' % (p77['target_diagnostics']['A4']['learned']['wins'],p77['target_diagnostics']['C4']['learned']['wins']),
        'UNTRAINED B2: %d/18 -> %d/18 higher-scored arrangements.' % (p77['target_diagnostics']['B2']['baseline']['wins'],p77['target_diagnostics']['B2']['learned']['wins']),
        'FIRST FRESH P/N/U TEST (pooled preference edges): %.2f%% -> %.2f%%.' % (groups['p79']['pooled_edges']['baseline']['mean_p_preferred']*100,groups['p79']['pooled_edges']['learned']['mean_p_preferred']*100),'',
        'PACKET83: SAME SCORES, TWO DIFFERENT WEIGHTINGS:']
    for arm in ('baseline','learned'):
        result=groups['p83'];text.append('  %s: %.2f%% pooled edges; %.2f%% equal-quartet; favourite credit %.1f/7.' % (arm,
            result['pooled_edges'][arm]['mean_p_preferred']*100,result['held_out_summary'][arm]['mean_p_preferred_pct'],result['favorite_prediction_credit'][arm]))
    text+=['Pooled edges is the original endpoint; equal-quartet is separately labelled for later comparisons.','',
           'PROPERTY WORDING:']
    for c in groups['p84']['pair_cells']:
        if c['property']=='colour':text.append('  A4/C4 colour %s: %+.2f pp (%s).' % (c['version'],c['learned']['shift_pp'],c['learned']['clear']))
    text+=['','TRANSPORT: packet90 '+groups['p90']['verdict']]
    for setting,r in groups['p91']['settings'].items():
        text.append('  %s: native learned both %s; %d/8 native property cells; transported %s.' % (setting,r['native_learned_both'],len(r['native_profile_cells']),r['transfer_verdict']))
    text+=['','OWN-FIVE TRAINING:']
    for packet in ('p92','p93','p94'):
        result=groups[packet];curve=result['training']['own5']
        text.append('  %s: %s; training minimum step %d; selected step %d.' % (packet,result['verdict'],curve['min_step'],curve.get('chosen_step',curve['steps'])))
    text+=['','PACKET94, COMMON SEVEN QUARTETS:']
    for arm in ('clean','own5','a4c4','a1c3'):
        r=p94['held_out'][arm];text.append('  %s: %.1f%% mean preferred probability; favourite first %d/7.' % (arm,r['mean_p_pct'],r['favourite_first']))
    text+=['','Packet89 excludes the trained sea quartet: its held-out set is '+groups['p89']['held_out_quartets']+'.',
        'These reductions reproduce recorded outcomes; they are not new independent training replications.',
        'Vector cosines and representation-map fitting remain retained auxiliary diagnostics.',
        'Original archive unchanged; no credentials, network, GPU, training or model calls.']
    return '\n'.join(text)+'\n'
