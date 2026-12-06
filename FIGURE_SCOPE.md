# Figure stage — review brief

## Nastya’s review — revisions pending

**Caption rule implemented:** captions and in-figure notes state what was tested, how the marks/units are defined and what happened, using direct affirmative descriptions. Remove rhetorical “not X / not Y” and caveat paragraphs from figures; retain methodological qualifications in `data/README.md` and the protocol material. This pass covers all eleven current main/supporting/candidate figures, including the legacy forms. Both PDFs were rebuilt, all eleven full captions were checked in extracted PDF text, plotted-data exports are unchanged and all 45 tests pass.

**Current display rule, superseding the earlier backend-faceted drafts:** all open-weight charts group Gemma 31B/12B, then Qwen 35B-A3B/4B, then Mistral and Llama, with adjacent Base/Post entries. Backend differences belong in the technical description and retained metadata, not visual partitions. This is implemented in F2R/O1/O2, S1 and the legacy F2 scatter. O1 is now one twelve-checkpoint matrix with 66 descriptive observed-profile distances; the original 34 values and all 144 artwork means are unchanged. The additional 32 cross-cohort distances retain both endpoint cohorts and an explicit flag, and do not identify backend-independent family effects. All 44 tests and both clean-copy figure builds pass; updated PDFs and previews have been checked.

The eight-page first draft remains the current rendered artifact; the decisions below are the next revision brief, not claims that it has already been replaced.

- **F1 (agreed):** remove the diagrammed A sequence and technical-route panel C; put this information in methods prose. Replace the figure with all twelve original works grouped as three full quartets, with IDs and a clear statement that models received descriptions, not images; retain a worked description comparison in methods. Preserve the final accepted bank and source-image identity.
- **F2:** keep the comparison but explain every dot, the base/post axes, the equality line, vertical clouds versus near-equality clouds and the separate order diagnostics. Near-50% content scores do not establish random raw responding. The figure must not require prior knowledge of the analysis.
- **F3, F4, S1:** accepted in the first review; preserve their successful visual treatment.
- **F5C (agreed):** replace the overbroad wording-dependent heading with the actual result: most tested property directions survive rewording; colour reverses. Add the Qwen3.5-4B model label and define training-vocabulary/paraphrase bars and positive-side properties. Four of five tested property directions agree across both wordings; this does not imply identical effect sizes.
- **F6C/D:** explain C as a magnification of mapped/random target shifts, not new experiments. Explain D’s eight cells as contrast/space/transitions/marks × two wordings, excluding the already wording-unstable colour probes. Define direct recipient learning, mapped intervention, matched mapped random controls and layer/size settings. Preserve native counts 8/8, 6/8, 3/8 versus mapped 0/8, 0/8, 0/8 and their original fixed pass rules.
- **F6 follow-up:** make the zoom a visibly connected inset/magnifying-glass treatment of the near-zero area in A/B rather than a detached panel C. Preserve labelled zoom scale and target/setting mapping. D needs a fuller caption defining the eight property/wording cells and native versus mapped counts.
- **F2 follow-up:** the abstract axis explanation was insufficient for Nastya. Before deciding the replacement, use a small real-data excerpt with explicitly identified artwork pairs, direct base/post numbers and their matching labelled scatter points. Do not treat comprehension of the original compressed scatter as an acceptance requirement; a more directly readable paired-probability display is a candidate for the main report.
- **F2/baseline candidate completed:** Nastya understood the labelled two-pair example and approved trying a replacement. `figures/open-review/` now contains a three-page candidate: F2R’s 18 explicitly labelled anonymous comparisons with adjacent Base/Post columns; O1’s separate within-cohort baseline-distance matrices; O2’s twelve-checkpoint within-quartet mean probability profiles with order diagnostics. The missing baseline view was an editorial omission, not a methodological prohibition. All 648 bare pair/condition rows remain exported; anonymous artwork means are probabilities, not counted wins. Forty-four tests and a network/archive/project-denied clean reproduction pass; nine candidate outputs are byte-identical and all three rendered PDF pages have been checked. The original gallery remains intact pending this focused visual review.
- **S2:** remove from the narrative/review figure set. Training-loss tinkering is engineering history, not a central research result. Preserve curves and records in reproducibility materials; at most give the checkpoint-selection rule briefly in methods, including that evaluation choices did not select the step.

Explain the uncertain panels before rebuilding the review set. Do not silently rewrite the first reviewed draft or discard its supporting data.

Nastya's visual direction: clean, neutral, white background; fully legible, easy and enjoyable to read. Use restrained blue/slate (one secondary warm accent only when needed), dark sans-serif type, labelled axes/units, whitespace and direct annotations. No dashboard styling, decorative gradients, tiny footnotes, invented error bars or significance stars.

## Six main figures

- **F1 — Design and measurement:** controlled description comparisons, context/order manipulations, separate direct-score/API measurement routes and native interventions. Include actual description excerpts, explicitly not source images.
- **F2 — Six matched open-weight pairs:** base/post paired-content probabilities, movement and adjacent reversal diagnostics; facet historical versus native instrumentation.
- **F3 — All-eight API bare choices:** neutral within-API distances and within-quartet artwork choice profiles; no cross-quartet ranking.
- **F4 — Context effects and response geometry:** all-eight persona MAD beside order gaps, the C4 illustration and artist-name sensitivity. The 20-pp persona reference is practical, not inferential.
- **F5 — Learning and its limits:** target fit, matched-seven evaluation, wording-sensitive property profiles and quartet-specific differences. Match aggregation and retain failed outcomes.
- **F6 — Transport versus native learning:** target/property effects for mapped, native and random controls across tested depths/strengths. Native recipient learning is not transport.

Two supporting figures keep the main set readable: **S1** for all open anonymous persona/order profiles and native A3 exclusion sensitivity; **S2** for saved versus best-loss training steps.

## Deliverables and acceptance

Regenerable standard-library SVGs, a local HTML review gallery, self-contained captions and an exact plotted-data export. Render PDF and high-resolution PNG previews through the existing local Chrome, without installing plotting dependencies or contacting external services. Inspect every rendered figure, check text bounds, verify numbers/units/cohort/subset/endpoint labels, and exercise the SVG build in a clean network/archive-denied copy. No archive edits, model execution, commits, publication or full report drafting. Stop for Nastya's visual/argument review after the figure set.
