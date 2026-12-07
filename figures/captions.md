# Where Does Taste Live? — reading figure captions

Current reading order; original plot metadata and historical alternatives remain in `figure_data.json` and the SVG exports.

## STIM-A · Stimulus plate A · Apples

Colour and physical light. Reference images above; exact anonymous model descriptions below.

Source: `stimuli/index.html#STIM-A`

## STIM-B · Stimulus plate B · Portraits: original set

Mark-making and surface construction. Reference images above; exact anonymous model descriptions below.

Source: `stimuli/index.html#STIM-B`

## STIM-C · Stimulus plate C · Inland-water landscapes

Composition and spatial organisation. Reference images above; exact anonymous model descriptions below.

Source: `stimuli/index.html#STIM-C`

## FIG-1 · Open-weight artwork profiles

Figure 1. Open-weight artwork profiles. Each cell averages the artwork's paired-logit content probabilities against its three quartet opponents. Base and Post rows are adjacent within family. The right-hand columns show stable-pair counts and median absolute reversal gaps.

Source: `open-review/o2.svg`

## FIG-2 · Matched base/post comparisons

Figure 2. Matched base/post comparisons. Each row names an artwork pair, and each cell gives the probability assigned to its left-named artwork. Adjacent columns show the same comparison before and after post-training.

Source: `open-review/f2r.svg`

## FIG-3 · Open-weight baseline distances

Figure 3. Open-weight baseline distances. Each cell gives the mean absolute difference between two checkpoint profiles over eighteen anonymous pairs, in percentage points. The matrix follows the same family order as the artwork profiles.

Source: `open-review/o1.svg`

## FIG-4 · API baselines

Figure 4. API baselines. Left: mean absolute distances over eighteen anonymous, order-balanced pair profiles. Right: within-quartet artwork win rates from thirty comparisons per item.

Source: `f3.svg`

## FIG-5 · API context effects

Figure 5. API context effects. A shows persona MAD relative to bare; B shows the mean absolute display-order gap. C counts C4 wins under Maker against the bare reference. D shows bare-profile movement under correct and permuted artist labels.

Source: `f4.svg`

## FIG-6 · A compares own-five fitting in Qwen3.5-4B and 35B-A3B (18 arrangements per target)

Figure 6. A compares own-five fitting in Qwen3.5-4B and 35B-A3B (18 arrangements per target). B averages human-preferred probability over seven quartets. C shows 4B A4/C4 shifts vs clean: positive favours the labelled side, negative its opposite. T/P denote training vocabulary/paraphrase; W1/W2 are marks wordings. Four directions agree across the two tested wordings; colour reverses. D separates the 35B quartets. Curator calibration yielded 0/510 qualifying settings.

Source: `f5.svg`

## FIG-7 · A/B show target-probability shifts in 35B

Figure 7. A/B show target-probability shifts in 35B. Native learning fits a direction in 35B; the 4B direction and random source vectors are mapped into 35B. Boxed A/B points connect to magnifier C: the same mapped/random values on a −1 to 2 pp scale. D counts eight cells: contrast/space/transitions/marks × two wordings. A cell passes with all four scenes shifting as expected, mean shift ≥3 pp, and gain over random ≥3 pp. L19/L29 are layers; ×1/×3 are usual/triple norm limits.

Source: `f6.svg`

## S1 · Anonymous open-checkpoint persona effects and order sensitivity

Supporting figure S1. Anonymous persona profiles for all 12 checkpoints, grouped by family with adjacent base/post rows. Left: mean absolute change from bare in arithmetic artwork-aligned AB/BA probabilities across 18 pairs. Right: mean absolute AB–BA probability gap under each persona. Units are percentage points (pp). Outlines mark the original 20 pp practical reference. The bottom section compares Maker MAD over all 18 pairs with the 15 pairs excluding A3 for post-trained Gemma 12B and Qwen 4B.

Source: `s1.svg`
