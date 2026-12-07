# Analytical foundation — historical stage contract

This document records the original analysis-only stage; its authorization boundaries and completion counts are historical. The current research release, authorship, licenses and publication navigation are described in `README.md` and `NOTICE.md`. The numerical/data contracts below remain in force; publication adds no new collection or training.

The approved argument-to-evidence map is the editorial contract. This stage prepares a portable CPU-only analysis package, not the finished report or figures. Historical source files and the old code checkout remain unchanged. No model endpoints, GPU launches, training, credential resolution, publishing or automatic Git commit is authorized here.

## Data contract

`data/models.json` is a list of model/deployment records. Required keys are `model_id`, `kind` (`open` or `api`), `cohort`, `family`, `stage`, `expected_rows`. Open records also have `pair_group` (one matched base/post pair), `checkpoint`, `revision`, and `expected_profile_conditions` (profile -> list of conditions). Base uses stage `base`; instructed/post-trained uses `post`. Historical vLLM and later native Transformers cohorts remain distinct. API records retain request/catalogue identities and routing but omit account/response/session identifiers.

`data/open_observations.jsonl` and `data/api_observations.jsonl` contain one row per model/trial. Common fields:

- `model_id`, `trial_id`, `source_id`, `context_id`
- `pair_id` (lowercase `a1-a2`), `quartet` (uppercase `A`), `left_id`/`right_id` (uppercase artwork IDs)
- `profile` (`bare`, `attentive-viewer`, `maker`, `caretaker`, `collection-curator`, `art-history-professor`), `condition` (`anonymous`, `correct`, `permuted`), `orientation` (`ab`, `ba`)
- `display_a_id`, `display_b_id` (uppercase artwork IDs)

Open rows additionally retain raw `logp_a`, `logp_b`, `normalized_p_a`, `candidate_mass`. API rows retain parsed strict `choice` (`A`/`B`), not private provider IDs or raw account payloads. Canonicalization uses the actual display mapping, not an assumed preferred answer letter. There are 18 original within-quartet pairs. Historical open models have 288 rows each (bare three conditions + five anonymous profiles), native open models 648 (six profiles x three conditions), API models 3,240 (six profiles x three conditions x eighteen pairs x two orders x five repetitions).

`data/contexts.jsonl` preserves exact model-visible prompts, response candidates and row geometry; context IDs disambiguate instrument/scaffold/wave. `data/stimuli.json` preserves the artwork/description and persona banks and the recorded preference tiers used for interventions. `sources/register.json` maps source IDs to archive-relative paths and explains fields intentionally omitted.

## Analysis contracts

All code uses Python standard library only (Python >=3.9). No installation, networking or private archive access is required for reproduction.

- `analysis/open_weights.py`: `analyze(rows, models, excluded_artworks=()) -> dict`. Validate duplicates, probability finiteness/range, logits/probability agreement, exact per-model geometry and display/canonical mapping. Return `bare_pairs`, `geometry`, `checkpoint_movement`, `attribution_movement`, `persona_summaries`. Bare content=(AB margin-BA margin)/2, position=(AB margin+BA margin)/2; paired probability=sigmoid(content). Strict order consistency uses three-way sign including ties. Primary persona MAD uses arithmetic artwork-aligned probability averages, NOT paired logits. Retain all measured profile/condition coverage and both full and optional A3-excluded native sensitivity. Checkpoint comparisons stay within `pair_group`; no cross-cohort pooling. No new bootstrap/significance rules.
- `analysis/api_models.py`: `analyze(rows, models) -> dict`. Validate exact five valid distinct trials per model/profile/condition/pair/orientation, all expected cells, no duplicate model/trial, and actual display geometry. Return `cells` (canonical mean probabilities/counts), `persona_summaries` (all 120 with original field meanings), `orientation_diagnostics`, `bare_similarities` (every within-API model pair, by condition and blocked54), `artwork_win_counts`. Preserve C-B primary and C-A/A-B secondary, order-gap diagnostics and .20 practical reference; no causal claims, new p-values or global cross-quartet ranking.
- Parent-owned integration will export sources, compare reductions with retained references, and emit generated JSON/CSV plus a concise numerical readout via `python3 -m analysis.reproduce`. Tests run with `python3 -m unittest discover -s tests -v`.

## Approved saved-response extension

The later reading-draft revision adds `analysis/api_noise.py` and its integration in `analysis.reproduce`: 232 exact conditional relabeling references for the recorded API bank, preserving pair and display order. Existing descriptive metrics and the 0.20 practical reference stay unchanged. The reference mean and 95th percentile are exploratory sampling calibration under the exchangeability/independent-strata assumptions recorded in methods, not new p-values or retention rules. Tests cover independent labelled-allocation enumeration, order preservation, integer convolution, complete coverage and agreement with every original movement. No new model execution is involved.

## Acceptance

All six open-weight pairs and eight API respondents are covered, no duplicated screen/continuation observations, historical metrics and saved native summaries reproduce within declared numerical tolerance, newly derived native base/post metrics are labelled new reductions, and the same commands work from a clean copy without private absolute paths or network. Sources and release choices remain separate; this is a local working package, not a public release.

## Verified stage result

The initial panel foundation and the subsequently approved headline intervention extension are verified: 30 tests, original numerical reference agreement at absolute/relative 1e-10, and clean-copy reproduction with network and original archive/repository reads denied. All 26 generated artifacts matched byte-for-byte. The initial curator checked 79 input files unchanged; the intervention curator separately checked 105 (these overlapping counts are not a unique-file sum). Portable scans found no private workstation paths, recognized credential/account fields or broken documentation links. Headline intervention/transport outcomes now reproduce from saved scores; vector cosines/map fits and unrelated exploratory diagnostics remain retained only. See `INTERVENTION_SCOPE.md` for exact coverage. Consolidated figures and the full report remain subsequent work.
