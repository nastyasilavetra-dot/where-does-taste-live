# Methods and technical notes

*Companion to Where Does Taste Live?*

## Study design and interpretation

The study followed an exploratory sequence from behavioural measurement to activation interventions. Its operational measure of taste is a pattern of aesthetic choices over controlled artwork descriptions. The model input was text. Nastya reviewed the source artworks when supplying her own preferences.

The released checkpoints, deployed respondents and teaching sets supply descriptive comparisons. Backend, checkpoint revision, prompt scaffold, generation settings, collection wave, intervention depth and recipe vary across parts of the programme. The study does not isolate model size, architecture, openness or post-training procedure as individual causes. Matched base/post results describe the two released checkpoints under the recorded instrument.

The philosophical proposal in Section 7 concerns a future collaborative teaching method. The completed experiments tested learned directions and their behaviour; they did not compare expert elicitation, critiques, edits or alternative ways of encoding conditional knowledge, or localise the circuits implementing taste.

## Stimuli and human preferences

The original controlled-v4 bank has twelve artworks, organised into three disconnected within-quartet comparison graphs: A, apples/colour and light; B, portraits/mark-making; C, inland-water landscapes/composition and space. All six unordered comparisons appear within each quartet. Artist labels are anonymous, correct, or permuted by a fixed recorded mapping. Frozen role wording supplies Attentive Viewer, Maker, Caretaker, Collection Curator and Art History Professor alongside bare responding.

The source selections anchor controlled descriptions, rather than a population sample of art. Later banks add P/N/U (portraits, horses, interiors) and F/I/S/T/G/M/Z (flowers, violins, sea, streets, standing figures, Annunciations, nonfigurative compositions). The final real-artwork bank has 52 works in thirteen quartets. The portable package contains the descriptions, identities and recorded preference information; source artwork images are outside this export.

One person's preferences supply the personal-alignment target. The original choices, tiers and qualifications are retained in `data/stimuli.json` and the intervention metadata. For sea, S1 and S4 form a favoured tier: the evaluation compares each against the two lower-tier items, excluding their internal comparison. The other six common evaluation quartets contribute three preferred-over-other edges each. The programme therefore uses twenty-two preferred edges across the common seven quartets. These are personal preference targets, distinct from professional fitness for a design brief.

The synthetic bank has forty description pairs: five properties × two wordings × four carrier scenes. Each pair changes one property sentence. The probes were constructed with the proposed formal profile already known, and predictions were recorded before their scoring. Their results test those predictions under the chosen wording/carrier changes; they do not establish which properties caused particular choices in the separate artwork bank.

## Behavioural collection and execution routes

Historical open-weight scoring used vLLM 0.21.0, unquantized BF16, on Modal GPUs. The eight checkpoints comprise base/post versions of Llama 3.1 70B, Qwen3.5 35B-A3B, Mistral Small 3.1 24B and Gemma 4 31B. The recorded devices were B200 for Llama, dual A100-80GB for Qwen and Mistral, and H200 for Gemma. Each checkpoint has 288 observations: 108 bare rows across three attribution conditions and 180 anonymous persona rows.

The later native collection used Transformers/PyTorch on Modal L40S, with Qwen3.5 4B and Gemma 4 12B base/post checkpoints. Each has 648 observations: six profiles × three attribution conditions × eighteen pairs × two display orders. This instrument enabled hidden-state capture and intervention. Its completion scaffold and beginning-of-sequence handling were explicitly amended and remain distinct from the historical instrument. Native scoring used BF16 forward computation and output head, exported full-vocabulary logits as FP32, and performed subsequent normalization in NumPy FP64. The open panel totals 4,896 observations.

The eight deployed respondents each contributed 3,240 accepted strict one-letter choices: six profiles × three attribution conditions × eighteen pairs × two display orders × five repetitions. The combined total is 25,920. Opus, Sonnet, Gemini Pro, Gemini Flash, DeepSeek and Mistral Large were accessed through OpenRouter; Sol and Luna through Codex OAuth Responses. Recorded OpenRouter provider routes include Bedrock, Vertex global, pearl-research/fp8 and mistral/zdr. Provider, request/catalogue identity, client sampling/reasoning settings and source wave remain in `data/models.json`. Unspecified client settings are recorded as unspecified rather than inferred provider defaults. Deployment identities do not expose immutable hidden weights or private provider instructions.

The complete per-checkpoint identities, pinned open revisions, route metadata and measured profile coverage are machine-readable. The twelve open checkpoints and eight API respondents are grouped by scientific family in the report while retaining their execution provenance in the data. Screen and continuation observations are included once; physical request failures and recovery attempts are separate operational records.

## Candidate probabilities, pair geometry and order

For an open-weight comparison, let the two candidate-answer log-probabilities be logp_A and logp_B. The conditional probability of displayed candidate A is sigmoid(logp_A − logp_B). The candidate mass records the combined full-vocabulary probability assigned to the two answers. Open direct-score candidates preserve their leading spaces (` A`, ` B`); API choices are parsed as strict `A` or `B`.

For bare open geometry, write the displayed-A margins in the original and reversed orders as d_AB and d_BA. The content margin is (d_AB − d_BA)/2, the position term is (d_AB + d_BA)/2, and the paired content probability is sigmoid(content). This makes the reference artwork's identity explicit across the two orders. Strict order agreement uses a three-way sign rule, including ties. Reversal gaps compare artwork-aligned probabilities in the two orders. A paired content probability near one half can accompany strong positional dependence.

Base/post RMSE uses the fifty-four matched pair-by-attribution cells. Open baseline distances use mean absolute differences over eighteen anonymous paired probabilities. Within-quartet artwork scores average the item's three paired opponent probabilities, using the complement when the canonical edge points towards its opponent. These descriptive summaries can conceal cycles. Similarity between two near-neutral profiles also differs from agreement on strong choices.

Primary open persona effects use arithmetic artwork-aligned probabilities: the average of P(reference artwork | AB) and P(reference artwork | BA), calculated separately for the role and bare profiles. MAD then averages the absolute role-minus-bare changes across pairs. This is a different estimand from paired-logit content geometry.

API profiles average five choices in each display order. Artwork totals contain thirty comparisons per item. Persona MAD and attribution movement are calculated from the balanced canonical pair profiles. Mean order gap and strict-majority agreement accompany the movement summaries. A large averaged shift can include changing answer-position dependence.

The original 0.20 persona MAD reference means twenty percentage points and is a practical reference rather than a significance threshold. The report introduces no new significance test or retrospective persona-retention rule. Correct/permuted label effects measure attribution sensitivity; the design does not isolate a prestige coefficient.

The native Gemma 12B collection carries an A3 artist-recognition/attribution concern. Main figures retain the full bank. The native A3-excluded sensitivity removes the three incident edges and recalculates the relevant metrics; its numerical exports and supporting persona figure remain in the repository.

## Internal directions: fitting and evaluation

Model weights stayed frozen. A learned vector was added to the residual state at the end of the common question, before the alternatives. Qwen 4B used block index 15 and 2,560 trainable components; the effective Qwen 35B-A3B setting used index 19 and 2,048. Layer indices are zero-based. The 35B intervention checkpoint has a different pinned revision from the historical 35B behavioural panel.

Later comparisons cross two display orders with three answer-code mappings. An artwork target has three opponents and eighteen fitting arrangements. An arrangement counts as a probability win when the target's normalized candidate probability exceeds one half; the early packet-77/81 fitting endpoints additionally retain their recorded candidate-validity gate. These counts are direct score comparisons. Candidate-mass and top-answer health checks remain separate fields.

A4/C4 combined Nastya's A4 choice with the clean model's low-ranked C4. It was not originally a fit to all of her taste. Own-five used A4/B2/P3/N4/U1 and excluded C2. The different-taste control used A1/C3. Exact target lists, fitting examples, answer mappings and effective per-run settings are exported in `data/intervention_reproduction/inputs.json`.

The first new-artwork evaluation used P/N/U. The later common personal-alignment evaluation used F/I/S/T/G/M/Z. The mean human-preferred probability first averages arrangements within an edge, then preferred edges within a quartet, then quartets equally. Favourite-first counts use the recorded within-quartet ranking rule and the accepted favourite tier. Stable edges require the preferred item to receive the higher score under every arrangement. These summaries answer different questions.

Packet 83's original primary endpoint instead pooled its twenty-two preferred edges, giving the sea quartet extra weight. This reproduces clean/A4C4 scores of 49.33%/49.42%. Equal-quartet aggregation of the same observations gives 49.43%/49.91%. The main report preserves the original packet-83 endpoint, and uses the later equal-quartet convention for the subsequent common-bank comparisons. Packet 89 trained on sea and therefore evaluates six quartets, with eighteen preferred edges; it has a separate six-quartet comparison baseline.

A clear synthetic property effect requires the same shift sign in all four carrier scenes and an absolute mean shift of at least three percentage points, separately per wording. The eight recovery cells in transport comprise contrast, space, transitions and marks, each in two wordings. Colour is excluded from that recovery target because its source-direction effect reversed under paraphrase.

## Training selection and recorded success rules

The programme tested one trained direction per reported setting. Training recipes and selection rules changed across packets. Early experiments generally retained the final vector; later own-choice experiments addressed the failure of late saved steps. These changes remain visible in the experiment register rather than being presented as one common training recipe.

Packet 94 used AdamW with learning rate 0.01 and zero weight decay. It averaged gradients across all ninety fitting examples, started from a zero direction, and imposed the usual norm limit of half the clean residual-state norm at the designated calibration example. The run allowed at most ninety updates and saved the vector associated with each measured training loss. The specified early stop was a loss below 0.01; the completed run did not reach that stop. It selected step 51, whose loss was 0.027865, rather than the final step's 0.036050.

The recorded packet-94 rule required each own-five target to win at least fifteen of eighteen fitting arrangements, with healthy answers. `TASTE_SPECIFIC` then required at least five percentage points above clean and at least five above A1/C3 on the seven-quartet score. An additional two-point advantage over A4/C4 would have earned the separate `BEYOND_A4C4` suffix. The final result met the first rule and did not earn the suffix. Its answer-candidate mass met the recorded check: median mass on the two answers at least half the clean median.

The earlier 4B own-choice experiments used their own predeclared rule of at least five points above clean and above the A4/C4 comparison. Their rounded bar was 54.4%; own-five reached 54.3%. The 35B and 4B learning outcomes therefore have distinct recipe and decision-rule contexts.

The evaluation quartets were absent from each direction's fitting examples, but they were repeatedly inspected during the programme and influenced subsequent research choices. Packet 94's saved-step selection used training loss alone. This is fitting-held-out generalisation evidence rather than a globally untouched confirmatory test. The study has one human preference source and does not estimate population taste or run-to-run training variance. Repeated arrangements share the same artworks and do not supply independent artworks or replicated training runs.

## Mapping and transport controls

The 4B-to-35B mapping procedure was adapted from the primary software description of Metabasis. Its purpose was to carry an existing source direction without learning recipient aesthetic answers. Of eight hundred planned ordinary-text calibration inputs, 791 met the length condition. The procedure used 128 principal directions, an orthogonal rotation and an isotropic scale across twelve candidate recipient layers; held-out generic-text alignment selected the original recipient site.

The original native recipient control used layer 29, thirty-six fitting examples, AdamW at 0.02 and sixty updates. Revised recipient conditions tested layer 19 at the usual norm limit, layer 19 at three times that limit, and layer 29 at three times the limit. Mapped random source directions received the same transport and recipient-size treatment. The mapping fits and vector-cosine diagnostics are retained historical metadata; the portable reduction recalculates the behavioural score outcomes and decision rules.

The negative transport result concerns the tested calibration, map, sites and sizes. Direct recipient learning is a positive control for recipient capacity under those settings; it is a separate operation from successful translation of the original direction. Single fixed native/mapped/random vectors provide descriptive comparisons, without run-level uncertainty estimates.

The Curator construction is also reported at its actual stopping point. It tested 510 bounded settings through 6,120 calibration forwards. None met the joint add/subtract rule, so the planned held-out and changed-label calls did not occur.

## Portable analysis and document reproduction

The package exports 25,128 unique saved intervention score records in fifty-two source-linked series, plus the 6,120 Curator calibration rows. Seventeen milestone reducers recompute the load-bearing fitting, generalisation, property, transport and selection outcomes. Original numerical analyses remain comparison references. No activation tensors, learned-vector files, model weights or collection/training launchers are included in this analysis package.

Run `python3 -m unittest discover -s tests -v`, then `python3 -m analysis.reproduce`. Figure assets are rebuilt with `python3 -m analysis.figures` and `python3 -m analysis.open_baseline_figures`. Numerical analyses and SVG generation use only Python's standard library. The documented Chrome rendering step is local and optional; it does not collect model responses or change the source data.

Exact source aliases and archive-relative lineage are in `sources/register.json` and the intervention input register. Report figure numbers 1–7 correspond to existing assets O2, F2R, O1, F3, F4, F5 and F6 respectively. Supporting persona and training-step records remain available separately. No publication, licensing or authorship decision is implied by this working draft.
