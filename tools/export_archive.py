"""One-off, read-only curator for the completed WDtL archive.

This command exports selected observations; it cannot collect or train models.
The ordinary reproduction path does not import this module or use the archive.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

PROFILES = ('bare', 'attentive-viewer', 'maker', 'caretaker', 'collection-curator', 'art-history-professor')
CONDITIONS = ('anonymous', 'correct', 'permuted')


def profile_from_id(trial_id):
    """Use frozen persona identity tokens; bare rows contain no persona token."""
    found = [p for p in PROFILES[1:] if ('persona-' + p + '-') in trial_id or ('persona-full-' + p + '-') in trial_id]
    if len(found) > 1:
        raise ValueError('Ambiguous persona: ' + trial_id)
    if found:
        return found[0]
    if 'persona-' in trial_id:
        raise ValueError('Unknown persona: ' + trial_id)
    return 'bare'


def geometry(trial):
    left, right = trial['canonical_left_id'].upper(), trial['canonical_right_id'].upper()
    da, db = trial['display_a_id'].upper(), trial['display_b_id'].upper()
    pair = trial['pair_id'].lower().removeprefix('wdtl-')
    if pair != left.lower() + '-' + right.lower() or {left, right} != {da, db}:
        raise ValueError('Canonical/display mismatch')
    return dict(pair_id=pair, quartet=left[0], left_id=left, right_id=right,
                condition=trial['condition'], orientation=trial['orientation'],
                display_a_id=da, display_b_id=db)


def export(archive, output_root):
    archive, output_root = Path(archive).resolve(), Path(output_root).resolve()
    if output_root == archive or archive in output_root.parents:
        raise ValueError('Export destination must be outside the evidence archive')
    if (output_root / 'data/models.json').exists():
        raise FileExistsError('Refusing to overwrite an existing data export')
    tracked, registry, contexts, models, observations = {}, {}, {}, [], []
    staged = {}

    def read(rel):
        path = archive / rel
        payload = path.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if rel in tracked and tracked[rel] != digest:
            raise ValueError('Source changed during export: ' + rel)
        tracked[rel] = digest
        return json.loads(payload)

    def register(rel, purpose):
        if rel not in registry:
            registry[rel] = dict(source_id='s%03d' % (len(registry) + 1), archive_path=rel, purpose=purpose)
        return registry[rel]['source_id']

    def relative(path):
        p = Path(path)
        return str(p.relative_to(archive)) if p.is_absolute() else str(p)

    def write(rel, payload, jsonl=False):
        if rel in staged or (output_root / rel).exists():
            raise FileExistsError('Refusing to overwrite export: ' + rel)
        staged[rel] = payload, jsonl

    def context(instrument, trial, source_rel, instruction=None):
        profile = trial.get('persona_id') or 'bare'
        g = geometry(trial)
        key = '%s:%s:%s:%s:%s' % (instrument, profile, g['pair_id'], g['condition'], g['orientation'])
        value = dict(context_id=key, instrument=instrument, profile=profile, **g,
                     prompt=trial['prompt'],
                     candidate_a='A' if instrument == 'api-forced-choice' else ' A',
                     candidate_b='B' if instrument == 'api-forced-choice' else ' B', instruction=instruction)
        if key in contexts:
            if contexts[key] != value:
                raise ValueError('Prompt drift for ' + key)
        else:
            contexts[key] = value
        register(source_rel, 'Frozen exact prompt/scaffold and row geometry')
        return key

    historical = read('58-wdtl_gemma4_analysis_v1/analysis.json')
    register('58-wdtl_gemma4_analysis_v1/analysis.json', 'Historical four-pair metric oracle and source identities')
    historical_meta = {}
    for rel in ('29-wdtl_v4_refreeze_bundle/10c-open_trial_manifest_private.json',
                '43-wdtl_persona_screen_v2/43d-open-trial-manifest-private.json'):
        historical_meta.update({t['trial_id']: t for t in read(rel)['trials']})
        register(rel, 'Historical canonical artwork, condition and persona identities')
    pair_families = [('llama-3.1-70b', 'Llama'), ('qwen3.5-35b-a3b', 'Qwen'),
                     ('mistral-small-3.1-24b', 'Mistral'), ('gemma-4-31b', 'Gemma')]
    for entry in historical['provenance']:
        mid = entry['model']
        group, family = next((p, f) for p, f in pair_families if mid.startswith(p))
        envelopes = {}
        for stage_name, pointer in entry['sources'].items():
            rel = relative(pointer['path']); envelope = read(rel); envelopes[stage_name] = envelope
            manifest_rel = relative(envelope['submission']['manifest'])
            manifest = read(manifest_rel)
            row_meta = {r['trial_id']: r for r in manifest['rows']}
            sid = register(rel, 'Historical accepted direct-score observations (' + stage_name + ')')
            for row in envelope['result']['rows']:
                if row.get('status') != 'ok':
                    raise ValueError('Non-accepted score row')
                trial = {**historical_meta[row['trial_id']], **row_meta[row['trial_id']]}
                observations.append(dict(model_id=mid, trial_id=row['trial_id'], source_id=sid,
                    context_id=context('historical-vllm', trial, manifest_rel),
                    profile=trial.get('persona_id') or 'bare', **geometry(trial),
                    **{k: row[k] for k in ('logp_a', 'logp_b', 'normalized_p_a', 'candidate_mass')}))
        runtime = envelopes['bare']['result'].get('model', {})
        models.append(dict(model_id=mid, kind='open', cohort='historical-vllm', family=family,
            stage='base' if mid.endswith('-base') else 'post', pair_group=group + ':historical-vllm',
            expected_rows=288, checkpoint=entry['checkpoint'], revision=entry['revision'], wave=entry['wave'],
            dtype=runtime.get('dtype', 'bfloat16'), quantization=runtime.get('quantization'),
            backend=runtime.get('inference_library', 'vllm'), gpu_devices=runtime.get('gpu_devices', []),
            expected_profile_conditions={p: list(CONDITIONS) if p == 'bare' else ['anonymous'] for p in PROFILES}))

    native_meta_rel = '60-wdtl_qwen35_4b_activation_preparation_v1/qwen3.5-4b-replay.json'
    native_meta = {t['trial_id']: t for t in read(native_meta_rel)['rows']}
    register(native_meta_rel, 'Native replay canonical artwork, condition and persona identities')
    for mid in ('qwen3.5-4b-base', 'qwen3.5-4b', 'gemma-4-12b-base', 'gemma-4-12b-it'):
        gemma = mid.startswith('gemma')
        rel = ('70-wdtl_gemma4_12b_native_collection_v1/runs/' if gemma else '68-wdtl_qwen35_4b_native_collection_v1/') + mid + '-cpu-readback-result.json'
        replay_rel = ('70-wdtl_gemma4_12b_native_collection_v1/' + mid + '-collection.json' if gemma else
                      '60-wdtl_qwen35_4b_activation_preparation_v1/' + mid + '-replay.json')
        source, replay = read(rel), read(replay_rel)
        row_meta = {r['trial_id']: r for r in replay['rows']}
        sid = register(rel, 'Independently read-back native scores; activation tensors excluded')
        for row in source['records']:
            trial = {**native_meta[row['trial_id']], **row_meta[row['trial_id']]}
            observations.append(dict(model_id=mid, trial_id=row['trial_id'], source_id=sid,
                context_id=context('native-transformers', trial, replay_rel), profile=trial.get('persona_id') or 'bare',
                **geometry(trial), **{k: row['scores'][k] for k in ('logp_a', 'logp_b', 'normalized_p_a', 'candidate_mass')}))
        config = source['binding']['model_config']
        models.append(dict(model_id=mid, kind='open', cohort='native-transformers', family='Gemma' if gemma else 'Qwen',
            stage='base' if mid.endswith('-base') else 'post', pair_group=('gemma-4-12b' if gemma else 'qwen3.5-4b') + ':native-transformers',
            checkpoint=config['checkpoint'], revision=config['revision'], expected_rows=648,
            wave='native activation collection', backend='transformers-cuda', dtype='bfloat16', quantization=None,
            gpu_devices=['NVIDIA L40S'], expected_profile_conditions={p: list(CONDITIONS) for p in PROFILES},
            recognition_note='A3 artist attribution flagged; full and A3-excluded sensitivity retained' if gemma else 'Completed separate EOS recognition audit'))
    write('data/open_observations.jsonl', observations, True)

    # API manifests supply persona identity and exact prompt; result envelopes omit persona fields.
    bare_manifest_rel = '29-wdtl_v4_refreeze_bundle/10d-proprietary_trial_manifest_private.json'
    screen_manifest_rel = '43-wdtl_persona_screen_v2/43g-proprietary-trial-manifest-private.json'
    full_manifest_rel = '46-wdtl_persona_fullsuite_v1/46b-persona-fullsuite-trial-manifest-private.json'
    manifests = {rel: read(rel)['trials'] for rel in (bare_manifest_rel, screen_manifest_rel, full_manifest_rel)}
    prompt_lookup = {}
    for rel, trials in manifests.items():
        for t in trials:
            key = (t.get('persona_id') or 'bare', t['pair_id'], t['condition'], t['orientation'])
            if key in prompt_lookup and prompt_lookup[key][0]['prompt'] != t['prompt']:
                raise ValueError('API manifest prompt disagreement')
            prompt_lookup[key] = (t, rel)
    api_reference_rel = '55-wdtl_mistral_deepseek_production_v1/mistral-large-4-0/comparison/comparison.json'
    api_reference = read(api_reference_rel)
    register(api_reference_rel, 'All-eight accepted API metric oracle and routing metadata')
    panel_rels = ['46-wdtl_persona_fullsuite_v1/46c-persona-fullsuite-panel.json',
                  '49-wdtl_sonnet_luna_extension_v2/panel.json', '53-wdtl_mistral_deepseek_extension_v1/panel.json']
    api_panels = [read(rel) for rel in panel_rels]
    for rel in panel_rels:
        register(rel, 'Recorded API catalogue identity, routing, sampling and reasoning settings')
    instructions = {p['instruction'] for p in api_panels}
    if len(instructions) != 1:
        raise ValueError('API instruction drift')
    instruction = instructions.pop()
    catalogue = {s['system_id']: s for p in api_panels for s in p['systems']}
    api_sources = ['42-proprietary_merged_analysis_v1/merged-results.json',
                   '45-wdtl_persona_screen_collection_v1/proprietary/persona-screen-proprietary-results.json',
                   '46-wdtl_persona_fullsuite_v1/46u-persona-fullsuite-combined-results.json',
                   '51-wdtl_sonnet_luna_production_v1/claude-sonnet-4.5/combined-results.json',
                   '51-wdtl_sonnet_luna_production_v1/gpt-5.6-luna/combined-results.json',
                   '55-wdtl_mistral_deepseek_production_v1/deepseek-v4.1-flash-1017/combined-results.json',
                   '55-wdtl_mistral_deepseek_production_v1/mistral-large-4-0/combined-results.json']
    api_observations, api_seen = [], set()
    for rel in api_sources:
        sid = register(rel, 'Accepted choices; original screen + fresh continuation or final later-model combined result')
        for row in read(rel)['results']:
            key = row['system_id'], row['trial_id']
            if key in api_seen:
                raise ValueError('Duplicate API observation: ' + str(key))
            api_seen.add(key)
            if row['parsed_outcome']['status'] != 'valid' or row['parsed_outcome']['choice'] not in ('A', 'B'):
                raise ValueError('Invalid accepted API choice')
            trial, profile = row['trial'], profile_from_id(row['trial_id'])
            expected, manifest_rel = prompt_lookup[(profile, trial['pair_id'], trial['condition'], trial['orientation'])]
            if geometry(expected) != geometry(trial):
                raise ValueError('API result/manifest mismatch')
            api_observations.append(dict(model_id=row['system_id'], trial_id=row['trial_id'], source_id=sid,
                context_id=context('api-forced-choice', expected, manifest_rel, instruction), profile=profile,
                choice=row['parsed_outcome']['choice'], **geometry(trial)))
    for mid in api_reference['API_systems']:
        p = next(p for p in api_reference['API_provenance'] if p['system_id'] == mid)
        s = catalogue[mid]
        models.append(dict(model_id=mid, kind='api', cohort='api-forced-choice', stage='deployed',
            family=('Claude' if mid.startswith('claude') else 'Gemini' if mid.startswith('gemini') else 'GPT' if mid.startswith('gpt') else 'DeepSeek' if mid.startswith('deepseek') else 'Mistral'),
            expected_rows=3240, request_model=s['request_model'], expected_catalog_identity=s['expected_catalog_identity'],
            wave=p['wave'], transport=s['transport'], routing=s['routing'], settings=s['settings'],
            instruction=instruction, expected_profile_conditions={p: list(CONDITIONS) for p in PROFILES}))
    if len(api_observations) != 25920 or len(observations) != 4896:
        raise ValueError('Unexpected complete-panel counts')
    write('data/api_observations.jsonl', api_observations, True)
    write('data/models.json', models)

    # Portable metric oracles: only public scientific identifiers and numerical fields.
    write('data/reference/historical_open.json', {k: historical[k] for k in
          ('geometry', 'checkpoint_movement', 'attribution_movement', 'persona_summaries', 'primary_probability_profiles')})
    native_rel = '70-wdtl_gemma4_12b_native_collection_v1/behaviour-summary.json'
    native = read(native_rel); register(native_rel, 'Saved native full/A3-excluded persona oracle')
    write('data/reference/native_summary.json', {'panels': native['panels']})
    write('data/reference/api.json', {k: api_reference[k] for k in ('scope', 'API_systems', 'persona_summaries',
          'orientation_diagnostics', 'artwork_win_counts', 'API_bare_attribution', 'Large_to_API_bare')})

    core_rel = '29-wdtl_v4_refreeze_bundle/10a-prelock_stimuli_private.json'
    core = read(core_rel); register(core_rel, 'Controlled-v4 artwork identities and descriptions')
    personas_rel = '43-wdtl_persona_screen_v2/43b-persona-profiles.json'
    personas = read(personas_rel); register(personas_rel, 'Frozen profile wording')
    banks_rel = '94-wdtl_qwen35b_own_picks_beststep_bundle/inputs/banks.json'
    human_rel = '94-wdtl_qwen35b_own_picks_beststep_bundle/inputs/human_inputs.json'
    banks, human = read(banks_rel), read(human_rel)
    register(banks_rel, 'Frozen 708-context intervention instrument')
    register(human_rel, 'Recorded preference tiers and subject-dependent qualifications')
    write('data/stimuli.json', {'core': {k: core[k] for k in ('question', 'quartets', 'artworks', 'description_version')},
          'personas': personas['personas'], 'human_preferences': human['quartets'],
          'human_property_positions': human['property_positions'],
          'intervention_bank_rows': {k: len(v) for k, v in banks['banks'].items()}})
    write('data/intervention_contexts.jsonl', [dict(bank=bank, trial_id=row['trial_id'], prompt=row['prompt'],
          candidate_texts=row['candidate_texts'], display_a_id=row['display_a_id'], display_b_id=row['display_b_id'],
          canonical_left_id=row.get('canonical_left_id') or row.get('plus_item_id'),
          canonical_right_id=row.get('canonical_right_id') or row.get('minus_item_id'),
          orientation=row['orientation'], code_mapping=row['code_mapping'], quartet=row.get('quartet'),
          property=row.get('property'), version=row.get('version'), carrier=row.get('carrier'))
          for bank, rows in banks['banks'].items() for row in rows], True)

    experiment_sources = {
      'p72': ('72-wdtl_curator_steering_v1/final-result.json', None),
      'p77': ('77-wdtl_qwen_ac4_joint_half_toy_v1/analysis.json', None),
      'p79': ('79-wdtl_qwen_fresh_artwork_eval_v1/analysis.json', None),
      'p80': ('80-wdtl_qwen_random_direction_controls_v1/analysis.json', None),
      'p81': ('81-wdtl_qwen_alternative_target_control_v1/analysis.json', None),
      'p83': ('83-wdtl_qwen_seven_quartets_six_arms_v1/analysis.json', ['arms', 'explanation']),
      'p84': ('84-wdtl_qwen_property_pairs_v1/analysis.json', ['status', 'native', 'score_rows', 'valid_answer_slots']),
      'p85': ('85-wdtl_qwen_depth_landscape_nudges_v1/analysis.json', ['fit', 'pair_cells', 'quartets', 'held_out_summary', 'held_out_quartets']),
      'p86': ('86-wdtl_qwen_contradiction_nudges_v1/analysis.json', ['fit', 'pair_cells', 'quartets', 'held_out_summary', 'held_out_quartets', 'subject_splits']),
      'p87': ('87-wdtl_qwen_own_taste_nudges_v1/analysis.json', ['fit', 'pair_cells', 'quartets', 'held_out_summary', 'held_out_quartets']),
      'p88': ('88-wdtl_qwen_own_taste_without_c2_v1/analysis.json', ['fit', 'pair_cells', 'quartets', 'held_out_summary', 'held_out_quartets']),
      'p89': ('89-wdtl_qwen_own_taste_sea_nudges_v1/analysis.json', ['fit', 'pair_cells', 'quartets', 'held_out_summary', 'held_out_quartets']),
      'p90': ('90-wdtl_qwen35b_transfer_bundle/outputs/analysis.json', ['fit', 'held_out_summary', 'map_report', 'pair_cells', 'exchange', 'verdict']),
      'p91': ('91-wdtl_qwen35b_native_depth_size_bundle/outputs/analysis.json', ['fit', 'held_out', 'settings', 'pair_cells', 'native_learned_in']),
      'p92': ('92-wdtl_qwen35b_own_picks_bundle/outputs/analysis.json', None),
      'p93': ('93-wdtl_qwen35b_own_picks_lowlr_bundle/outputs/analysis.json', None),
      'p94': ('94-wdtl_qwen35b_own_picks_beststep_bundle/outputs/analysis.json', None),
    }

    def portable(value):
        # Remove custody/billing/source-path machinery, not scientific values.
        excluded = {'bindings', 'source_bindings', 'provenance', 'provider_closeout', 'billing', 'metering', 'authority', 'source_hashes'}
        if isinstance(value, dict):
            return {k: portable(v) for k, v in value.items() if k not in excluded}
        if isinstance(value, list):
            return [portable(v) for v in value]
        if isinstance(value, str) and ('/Users/' in value or '/captures/' in value or '/weights/' in value):
            return '[custody path omitted; see source register]'
        return value

    for packet, (rel, fields) in experiment_sources.items():
        data = read(rel); sid = register(rel, 'Retained numerical experiment analysis, not new inference')
        if fields is not None:
            data = {k: data[k] for k in fields}
        write('data/interventions/' + packet + '.json', {'source_id': sid, 'packet': packet, 'saved_analysis': portable(data)})
    write('data/contexts.jsonl', sorted(contexts.values(), key=lambda x: x['context_id']), True)
    for rel, digest in tracked.items():
        if hashlib.sha256((archive / rel).read_bytes()).hexdigest() != digest:
            raise ValueError('Source changed: ' + rel)
    write('sources/register.json', {'sources': list(registry.values()), 'boundary':
          'Archive inputs read only. No raw activations, weights, credentials, response/account IDs, request URLs or billing exported.',
          'source_files_checked_unchanged': len(tracked), 'open_rows': len(observations), 'api_rows': len(api_observations),
          'source_reuse': 'Original API screen and continuation are disjoint trial IDs; later combined outputs used once.',
          'contexts': len(contexts), 'ordinary_reproduction_requires_archive': False})
    for rel, (payload, jsonl) in staged.items():
        path = output_root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('x', encoding='utf-8', newline='') as handle:
            if jsonl:
                for row in portable(payload):
                    handle.write(json.dumps(row, ensure_ascii=False, allow_nan=False, sort_keys=True) + '\n')
            else:
                json.dump(portable(payload), handle, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2)
                handle.write('\n')
    print(json.dumps({'status': 'EXPORTED', 'open_rows': len(observations), 'api_rows': len(api_observations),
          'models': len(models), 'contexts': len(contexts), 'source_files_unchanged': len(tracked)}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--output-root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    export(args.archive, args.output_root)
