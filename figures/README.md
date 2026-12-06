# Figure review draft

Six main figures and two supporting figures, ready for Nastya’s readability and argument review. The full report has not been drafted and nothing has been published.

## Read

- [`wdtl-figures-review.pdf`](wdtl-figures-review.pdf): eight landscape pages, selectable vector graphics and full captions.
- [`index.html`](index.html): self-contained local gallery; open directly in a browser.
- [`previews/`](previews/): individual high-resolution PNGs, including titles and captions.
- [`captions.md`](captions.md): caption text and repository-relative source-table links.
- [`figure_data.json`](figure_data.json): exact unrounded plotted values and metadata. The SVGs round drawing coordinates, not source values.

## Figures

- **F1 — Design and measurement routes:** controlled descriptions, arrangements, execution routes and separate measurement instruments.
- **F2 — Matched open checkpoints:** all six base/post pairs; historical vLLM and native Transformers remain separate, with reversal diagnostics beside the content geometry.
- **F3 — API baselines:** all eight respondents, their anonymous pair-profile distances and within-quartet choice rates.
- **F4 — API context:** persona movement, order gaps, the C4 Maker example and artist-label sensitivity.
- **F5 — Preference learning:** own-five fit, the failed Curator calibration, the common seven-quartet evaluation, wording-sensitive property profiles and quartet-specific differences.
- **F6 — Transport:** mapped directions versus native recipient learning and random controls across tested depths/strengths.
- **S1 — Open persona profiles:** all twelve checkpoints, order sensitivity and native Maker A3-exclusion sensitivity.
- **S2 — Training steps:** lowest recorded loss versus the vector actually saved; no implied run-to-run uncertainty.

White backgrounds, dark sans-serif type, restrained blue/slate and one muted secondary accent. Text inside the SVGs is at least 20 px on their 1440 px-wide canvases. Scales and units are explicit. Fixed observations and single trained directions are descriptive, not invented error bars. The historical persona reference remains practical rather than inferential. API sampled choices and open candidate probabilities are not pooled.

## Regenerate

From the repository root, using Python’s standard library:

```sh
python3 -m unittest discover -s tests -v
python3 -m analysis.reproduce
python3 -m analysis.figures
```

This path needs no installation, credentials, private archive, network, GPU or model execution. `analysis.figures --output PATH` changes the figure destination; it reads the standard `outputs/` reductions. An optional existing-Chrome renderer provides PDF/PNG exports and browser text-bound checks:

```sh
python3 tools/render_figures.py
```

The renderer uses a temporary Chrome profile and loopback HTTP. It blocks other host resolution and does not use external services. Its scratch directory and Chrome binary are configurable through `--scratch` and `--chrome`; no browser installation or global configuration is changed.

## Verified

Forty tests pass on Python 3.9.6 and 3.14.9. A clean copy containing only exported inputs and code, without precomputed results, rebuilt 37 generated artifacts byte-for-byte on 3.9.6 while network and original archive/repository reads were denied. Denial controls were exercised, not merely configured. All eight SVGs also match byte-for-byte on 3.14.9. Unrounded numerical exports agree at the existing `1e-10` tolerance; the largest observed cross-version float difference was `5.551115123125783e-16`. The original sequential accumulation order is explicit where a near-zero sign flag depends on it; no scientific threshold changed.

The browser audit found zero outside text and zero text overlaps. Every source preview was inspected; actual PDF pages were checked using a full contact sheet, with repaired F5/F6 pages reinspected at full size. Text extraction confirms all eight full captions and the absence of the browser’s local-URL footer.

Checks: [`render_check.json`](render_check.json), [`portability_check.json`](portability_check.json), [`pdf_check.json`](pdf_check.json). These are technical checks, not a substitute for Nastya’s review. No archive mutation, new inference, commits, licensing decision or publication occurred.
