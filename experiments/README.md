# Intervention evidence included in the foundation

This directory explains the retained experimental material; it contains no live runner. Ordinary reproduction cannot launch a model or train a direction.

The source-linked original analyses under `data/interventions/` provide comparison references for these selected milestones. Their headline outcomes are now recalculated from saved scores under `data/intervention_reproduction/`:

- **72:** Gemma Curator mean-difference steering calibration. No usable setting; 6,120 calibration forwards, no held-out/changed-label test forwards.
- **77:** Joint A4/C4 target learning and label-code diagnostics.
- **79–81:** Fresh-artwork generalisation, random-direction controls and an alternative target direction.
- **83–84:** Stronger fresh-quartet comparison and hypothesis-informed synthetic formal-property probes. Synthetic tests are a separate instrument, not a causal explanation already established for the artwork choices.
- **85–89:** Depth/landscape targets, contradictions and exceptions, own-choice targets, removal of C2, and sea-specific targets.
- **90–91:** Translated 4B-to-35B directions and native recipient positive controls across depth/size. The tested mapping did not carry over the learned preference; this is not a general impossibility result.
- **92–94:** Native 35B own-five fitting, lower learning rate, and best-training-step selection. Preserve the failed earlier fits alongside packet 94's recorded `TASTE_SPECIFIC` result.

The headline reproduction covers target fits and validity, generalisation, property-wording profiles, random/alternative controls, behavioral transport verdicts and saved training-loss/checkpoint-selection summaries. Generated figure-input CSVs use recalculated values; the original analyses remain unchanged reference outputs. Vector cosines and representation-map fitting are retained auxiliary diagnostics, not freshly recomputed. No original activations, vectors, trained weight files or collection/training harnesses are included.

The final 708-context instrument and the recorded human preference tiers are in `data/`. The own-five direction used A4/B2/P3/N4/U1 and excluded C2. The earlier A4/C4 direction was not fitted to the researcher's taste. Keep mean preferred-item probability, favourite-first count, robust edges and fitting success separate. Later seven-quartet sets were reused during development; packet 94's checkpoint selection used training loss, but its evaluation set was not globally untouched.

The complete expensive-execution recipes and numerical-custody records remain in the original source packets. The portable score source aliases and scientific metadata are indexed in `data/intervention_reproduction/inputs.json`; earlier reference paths remain in `sources/register.json`. Ordinary `python3 -m analysis.reproduce` now rebuilds the headline intervention/transport tables on CPU without the archive. Repeating training or model scoring, if desired, is separate work with a separate scope.
