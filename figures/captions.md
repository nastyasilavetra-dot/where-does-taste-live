# Where Does Taste Live? — figure captions

Review draft. Figures describe the verified saved observations and intervention results.

## F1 · Study design and measurement routes

Models chose between controlled artwork descriptions. A summarises the artwork banks, attribution labels, prompted roles and answer arrangements. B shows excerpts from an anonymous apples comparison. C identifies the execution routes for checkpoint scoring, API choices and internal interventions. Open checkpoints were measured through candidate probabilities; API respondents supplied repeated choices.

Sources: `data/models.json`, `data/stimuli.json`, `data/intervention_reproduction/inputs.json`

## F2 · Matched base and post-trained open-checkpoint content profiles

Each panel compares base and post-trained content probabilities for 54 matched cells: 18 artwork pairs under three attribution conditions. Each dot tracks the same artwork within its pair on both axes; the dashed equality line marks identical probabilities. Content probability is sigmoid((ABmargin−BAmargin)/2). Paired RMSE summarises base/post probability differences in percentage points. The adjacent diagnostics give the post-trained anonymous stable-pair count and median absolute reversal gap.

Sources: `outputs/tables/open_bare_pairs.csv`, `outputs/tables/open_checkpoint_movement.csv`, `outputs/tables/open_geometry.csv`

## F3 · API baseline distances and within-quartet choices

Bare, anonymous API profiles are compared by mean absolute distance over 18 artwork-aligned, order-balanced pair probabilities (pp). The symmetric matrix has zero diagonal and a fixed 0–25 pp scale. Adjacent win rates use 30 comparisons per artwork within its own quartet. C4 bare win counts are 0 across all models.

Sources: `outputs/tables/api_bare_similarity.csv`, `outputs/tables/api_artwork_wins.csv`

## F4 · API persona, order and artist-label sensitivity

A shows each persona’s mean absolute probability change from bare; B shows the mean absolute gap between the two display orders, AB and BA. Both upper panels use order-aligned artwork probabilities, the same respondent roster and a shared magnitude scale. Outlines mark the original practical 20 pp reference. C counts C4 landscape wins under Maker against the bare reference. D shows mean absolute changes from anonymous labels to correct and permuted artist labels under bare prompts.

Sources: `outputs/tables/api_persona.csv`, `outputs/tables/api_orientation.csv`, `outputs/tables/api_artwork_wins.csv`, `outputs/tables/api_attribution.csv`

## F5 · Learning preference patterns—and their limits

A compares own-five fitting for A4/B2/P3/N4/U1 in Qwen3.5-4B and 35B-A3B, using 18 arrangements per target. B averages human-preferred probability equally over seven evaluation quartets. C shows the 4B A4/C4 direction’s property shifts under two wordings: contrast, flat space, sharp transitions and drawn marks retain their direction; colour reverses. D gives the 35B own-five and A4/C4 results by quartet. Curator calibration yielded 0 qualifying settings out of 510.

Sources: `outputs/tables/intervention_fit.csv`, `outputs/tables/intervention_held_out.csv`, `outputs/tables/intervention_property_profiles.csv`, `outputs/tables/intervention_quartets.csv`, `outputs/tables/curator_calibration_settings.csv`

## F6 · Native learning shifts preferences; mapped effects stay near zero

A and B show A4/C4 target-probability changes in the 35B recipient relative to clean scoring. Native directions were fitted in the recipient; mapped directions originated in the 4B model. C enlarges the mapped and random effects near zero. D counts recovery of contrast, flat space, sharp transitions and drawn marks in two wordings each. A cell passes when all four scenes shift in the expected direction, the mean reaches 3 pp, and the gain exceeds the random control by at least 3 pp. L19/L29 give the intervention layer; ×1/×3 give its size limit.

Sources: `outputs/tables/intervention_fit.csv`, `outputs/tables/intervention_property_profiles.csv`, `outputs/tables/transport_settings.csv`

## S1 · Anonymous open-checkpoint persona effects and order sensitivity

Anonymous persona profiles for all 12 checkpoints, grouped by family with adjacent base/post rows. Left: mean absolute change from bare in arithmetic artwork-aligned AB/BA probabilities across 18 pairs. Right: mean absolute AB–BA probability gap under each persona. Units are percentage points (pp). Outlines mark the original 20 pp practical reference. The bottom section compares Maker MAD over all 18 pairs with the 15 pairs excluding A3 for post-trained Gemma 12B and Qwen 4B.

Sources: `outputs/tables/open_persona.csv`, `outputs/tables/native_A3_excluded_persona.csv`

## S2 · Saving the final training step can discard a better-fitting direction

Recorded own-five training-loss trajectories for packets 92–94. Hollow circles mark the minimum recorded training loss; filled centres mark the saved vector. Packets 92/93 saved the final step. Packet 94 saved the checkpoint with the lowest recorded training loss. The vertical axis uses a logarithmic scale.

Sources: `outputs/tables/intervention_training_curves.csv`, `outputs/tables/intervention_fit.csv`
