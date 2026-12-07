# Exported data and measurement contract

## Observation tables

`models.json` records twenty scientific respondents: twelve open-weight checkpoints and eight API deployments. Every open checkpoint is labelled with its matched `pair_group`, stage, cohort, checkpoint and revision. API records retain the recorded request/catalogue identity, collection wave, route, provider pin where applicable and generation/reasoning settings. Null sampling settings mean unspecified by the client, not a verified effective provider default.

`open_observations.jsonl` has 4,896 rows. Eight historical vLLM checkpoints have 288 each: bare × three attribution conditions, plus five anonymous persona profiles. Four native Transformers checkpoints have 648 each: six profiles × three conditions. Each measured profile/condition has eighteen within-quartet pairs in both orientations.

`api_observations.jsonl` has 25,920 accepted strict A/B choices: eight systems × six profiles × three conditions × eighteen pairs × two orientations × five repetitions. Screen rows and fresh continuation rows are disjoint; later-model combined outputs are included once. These counts are accepted observations, not physical request attempts or GPU jobs.

Common identifiers are `model_id`, `trial_id`, `source_id`, `context_id`, `profile`, `condition`, `pair_id`, `quartet`, `left_id`, `right_id`, `orientation`, `display_a_id` and `display_b_id`. Artwork IDs use uppercase (`A1`), original pair IDs lowercase (`a1-a2`). Canonical-left is an identity convention, not a claim that the left item is preferred.

Open rows preserve `logp_a`, `logp_b`, `normalized_p_a` and `candidate_mass`. API rows preserve the accepted `choice`, not raw provider/account payloads. Choice canonicalization uses the actual display mapping.

## Instruments

`contexts.jsonl` contains 1,584 distinct prompt/geometry records across the historical, native and API instruments. It preserves exact user/completion prompt text and the recorded API client instruction. Open direct-score candidates include the leading space (` A`, ` B`); strict API output choices do not (`A`, `B`). Context IDs never merge the three instruments. They do not purport to expose hidden provider prompts.

`stimuli.json` contains the original controlled twelve-artwork descriptions, identities, attribution permutations, frozen persona wording and recorded later human preference tiers/qualifications. No source artwork image is included. `intervention_contexts.jsonl` retains the final 708 contexts: ABC 108, FZ 252, PNU 108 and synthetic PAIRS 240. Synthetic plus/minus item IDs are not original artwork IDs.

## Estimands and units

For bare open scores, write the displayed-A margin in each orientation as d_AB and d_BA. Content = (d_AB − d_BA)/2; position = (d_AB + d_BA)/2; the paired content probability is sigmoid(content). Order agreement uses a three-way sign rule, including ties. Base/post movement compares matched groups only, separately by condition and as blocked 54 cells. This is not a pooled cross-cohort estimate.

Open-chart layout is family-first, not backend-first: Gemma 31B/12B, Qwen 35B-A3B/4B, Mistral, Llama, with adjacent Base/Post entries. O1 describes all 66 unordered checkpoint pairs in one matrix: mean absolute difference over 18 anonymous paired content probabilities, expressed in percentage points. Cross-cohort cells compare recorded profiles and can include instrument/collection differences; they are not backend-controlled counterfactuals or isolated family/size effects. `left_cohort`, `right_cohort` and `cross_cohort` stay explicit in the exported distance records. No family-level pooling or API/open calibration is implied by co-display. O2 averages each artwork’s paired probabilities against its three same-quartet opponents, not observed win counts.

Primary persona profiles instead use (P(left | AB) + P(left | BA))/2. MAD compares this arithmetic profile against the same-condition bare profile. The Attentive Viewer supplies the secondary framing comparison. API profiles use the corresponding balanced five-vote means. The practical MAD reference is 0.20, not statistical significance.

Generated probability/MAD/RMSE CSV fields are fractions, 0–1. Log-odds fields are log-odds. Human-readable readout values explicitly marked `pp` have been multiplied by 100. Retained intervention analyses preserve their historical field-specific units, including `_pp`, `_pct`, and `_percent` conventions; do not assume one shared scale.

## References and retained interventions

`reference/` stores selected numerical oracles from the original analyses. The reproduction checks continuous historical geometry, movement and persona metrics, all eight API respondents, and native full/A3-excluded primary profiles. The broad historical API comparison oracle also contains two Mistral Small comparison rows; only systems in its explicit eight-system `API_systems` roster count toward the API panel. Historical bootstrap intervals are retained, not newly recalculated. No new inferential rule is introduced.

The later approved sampling-reference extension is exploratory: `outputs/tables/api_noise_benchmark.csv` contains 120 persona–bare, 96 role–Attentive and sixteen bare attribution–anonymous contrasts. Its `observed_mad`, `reference_mean_mad`, `reference_median_mad` and `reference_p95_mad` fields are fractions, 0–1. Exact conditional relabeling preserves pair/display order and the observed pooled answer totals. The reference assumes exchangeable accepted responses and independent strata, including stability across collection phases; it is separate from effect confidence intervals and the unchanged 0.20 practical reference.

`interventions/pNN.json` contains source-linked original analyses, retained as numerical references and for excluded auxiliary diagnostics. The generated `intervention_outcomes.csv` now contains recalculated headline values labelled `recomputed_from_scores`; it no longer indexes copied summaries. Native base/post and the expanded API comparison table are also new reductions of saved observations, not new model experiments.

`intervention_reproduction/inputs.json` preserves the scientific row order, candidate-zero/letter mapping, original fitting examples, preference edges/tiers, held-out subsets, recipe/selection metadata and archive-relative source aliases. Identical recorded series are stored once within their measurement cohort, not treated as independent replications. `scores.jsonl` has 25,128 unique `(series_id, trial_id)` observations with probability, candidate mass, two log-probabilities and top-token slot validity. Recorded prompt hashes and token/decoded-label identities were checked during export. `calibration_scores.jsonl` has 6,120 original calibration job/score rows; the reduced protocol and per-setting references are alongside it. The curator checked its 105 source files unchanged. Common optimizer fields and effective per-run training settings are distinct: the latter record actual layer, width and accumulation count after runner overrides, not the inherited recipe template.

Seventeen milestone reductions cover the evidence used for the main intervention/transport figures. Pooled preference-edge versus equal-quartet scores are separate labelled rows; packet 89 excludes its trained sea quartet; packet 91's ten-new-quartet result is separate from the common seven. Packet 77/81 strict fitting endpoints retain per-slot validity; later probability-win counts and median answer-health rules retain their original definitions. Original loss histories reproduce final-step versus best-training-loss checkpoint selection. No activations, vectors, weights or model execution are required.

The complete original evidence, operational attempts, unused designs, activations and weights remain outside this package. This export supports portable analysis without replacing that archive or claiming every historical experiment is independently runnable from these files.

## Interpretation notes

Figure captions describe the stimulus, measurement, marks and observed results directly. The methodological qualifications are collected here and in the protocol records.

The operational domain is text-mediated formal preference. Source artworks anchor the descriptions; models chose between linguistic representations. Repeated display/answer-code arrangements concern the same artworks and are not independent artworks or replicated training runs. Open conditional candidate probabilities and sampled API-choice frequencies remain separate instruments. Within-quartet artwork means are descriptive opponent averages; they can hide cycles and do not identify a global artwork ranking.

Paired-logit content scores separate the recorded content and position terms. A score near 50% can coexist with strong display-order dependence. Large persona or attribution movement can include response-geometry changes; order diagnostics and candidate-answer health therefore accompany preference summaries. Artist-label sensitivity does not by itself isolate prestige. Similarity between two flat profiles does not establish a shared strong preference. Backend, checkpoint revision, response scaffold and collection differences limit causal comparisons of family, size and training stage. The original 0.20 persona MAD reference is practical rather than an inferential significance threshold.

The native Gemma 12B analysis carries an A3 artist-recognition/attribution concern. Full-bank charts retain A3; S1 and the exported native sensitivity tables recalculate the relevant profiles after removing its three incident pairs.

The A4/C4 intervention combined the researcher’s A4 choice with C4 as an experimenter-selected low-ranked target. It was not originally a fit to her complete taste. The own-five direction fitted A4/B2/P3/N4/U1. The 4B and 35B recipes differ and do not isolate model size as a cause. Their common seven evaluation quartets were absent from fitting and repeatedly inspected during the research. The synthetic property probes were written with knowledge of the predicted profile; four scenes per cell check consistency rather than constituting a population sample. Their results describe the learned behaviour and do not establish which properties caused choices in the separate artwork bank.

The transport conclusions apply to the tested representation mapping, calibration data, layers and sizes. The original late-layer native control was weak; revised settings established recipient learning. Fitting a new recipient direction is native relearning, while transport maps an existing source direction without fitting recipient artwork answers. Fixed trained/mapped/random directions supply descriptive points rather than uncertainty intervals. The saved training trajectories use different recorded recipes; they do not estimate run-to-run training variability. Packet 94 selected its saved step by training loss, independently of its evaluation outcomes.
