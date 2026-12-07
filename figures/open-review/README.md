# Accepted open-weight figures

These displays are accepted as report Figures 1–3. The source identifiers F2R/O1/O2 are retained for reproducibility. Open charts follow Gemma 31B/12B, Qwen 35B-A3B/4B, Mistral and Llama, with Base/Post adjacent. Backend provenance remains in the technical metadata. The historical verification below records the earlier focused review; current report checks are in `outputs/report_check.json`.

- **F2R:** all eighteen anonymous comparisons with literal artwork-pair row labels and adjacent Base/Post probabilities for all six matched families. This preserves the original paired-logit content probability, not an arithmetic persona profile.
- **O1:** one family-ordered 12 × 12 baseline-distance matrix, covering all 66 unordered checkpoint pairs. All 34 previously displayed distances are unchanged; 32 additional descriptive distances fill the cross-cohort cells. Both endpoints’ cohort identities and a cross-cohort flag remain in the data. This compares observed profiles, not backend-controlled counterfactuals; no API distances or pooled family score is computed. Fixed 0–60 pp scale covers the maximum observed 51.27 pp distance without saturation.
- **O2:** each artwork’s mean order-adjusted probability against its three within-quartet opponents. Includes all twelve checkpoints and twelve artwork IDs, plus reversal-consistency counts and median absolute order gaps. These are probabilities, not counted API wins or a global ranking. Native Gemma’s A3 artist-recognition concern is flagged; the full bank is shown.

Read `wdtl-figures-review.pdf` or open `index.html`. Individual SVGs, PNG previews and captions are alongside them. `figure_data.json` retains exact plotted values. `pair_probabilities.csv` retains all 648 bare pair/condition cells, including correct and permuted artist labels that are not drawn in the anonymous candidate. `baseline_distances.csv` and `artwork_probabilities.csv` are new descriptive reductions of saved probabilities, not new experiments. Original scoring and thresholds are unchanged.

From the repository root:

```sh
python3 -m analysis.reproduce
python3 -m analysis.open_baseline_figures
python3 tools/render_figures.py --figures figures/open-review
```

The first two commands use Python’s standard library and local exported inputs only. The optional renderer uses existing Chrome and loopback HTML. No inference, GPU, archive mutation, commit or publishing is involved.

Historical verification: 44 tests pass on Python 3.9.6. A clean copy with network and original archive/project/repository reads denied rebuilt all nine SVG/HTML/CSV/JSON/text outputs byte-identically, starting without precomputed analysis outputs. `portability_check.json` records that check. The renderer reports zero outside text and zero text overlaps. All three actual PDF pages were rendered with Poppler and inspected, and text extraction confirms all three captions are complete with no browser URL footer. These displays were subsequently accepted and integrated into the main report.
