# Reading figures and reproducibility exports

The current eleven-page gallery contains three stimulus plates, the seven result figures in report order, and supporting persona figure S1. The same stimulus plates and result figures are integrated in the 36-page report. Its Appendix B contains the complete prompt, quartet/target key and credits.

## Read

- [`wdtl-figures-review.pdf`](wdtl-figures-review.pdf): eleven landscape pages with complete captions.
- [`index.html`](index.html): self-contained reading gallery, including embedded source images.
- [`previews/`](previews/): current `stim-a`–`stim-c`, `fig-1`–`fig-7` and `s1` PNGs. Earlier previews are retained as historical exports.
- [`captions.md`](captions.md): current reading-order captions and source-asset aliases.
- [`figure_data.json`](figure_data.json): `reading_figures` defines presentation order; `figures` retains the eight original exports and exact unrounded plotted data.

## Current reading order

- **Stimulus A–C:** twelve original works, source identities and exact anonymous descriptions.
- **Figure 1 — Artwork profiles:** `open-review/o2.svg`.
- **Figure 2 — Directly labelled Base/Post comparisons:** `open-review/f2r.svg`.
- **Figure 3 — Family-ordered open-weight distances:** `open-review/o1.svg`.
- **Figure 4 — API baselines:** `f3.svg`.
- **Figure 5 — API context effects:** `f4.svg`.
- **Figure 6 — Preference learning:** `f5.svg`.
- **Figure 7 — Transport:** `f6.svg`.
- **S1 — Supporting open-model persona/order profiles:** `s1.svg`.

The original F1 design diagram, F2 scatter and S2 training-step figure remain reproducibility exports, outside the narrative/review selection. Curves, saved-step records and original plotted values are retained. Artifact IDs and report figure numbers are distinct and mapped above.

## Regenerate

From the repository root, in order:

```sh
python3 -m analysis.reproduce
python3 -m analysis.figures
python3 -m analysis.open_baseline_figures
python3 tools/render_report.py
python3 tools/render_figures.py
```

The first three commands use Python’s standard library. The final two use existing local Chrome; report assembly additionally uses `markdown-it-py` and `beautifulsoup4`. Numerical reproduction requires no private archive, credentials, network, GPU or model execution. Six optional document tests skip explicitly if the document packages are absent.

The ingredient exporter alone recreates its earlier eight-plot gallery. `render_report.py` then assembles the current gallery from the actual report selection and exact stimulus-bank inputs; run it before the gallery renderer. Both renderers use temporary profiles and loopback HTTP with external resolution blocked. Their `--scratch` and `--chrome` flags do not change global configuration. The standalone stimulus booklet remains independently rebuildable.

## Final reading-edition verification

All 62 tests pass. Saved-score reproduction passes; all 27 regenerated numerical files match current outputs byte-for-byte. The eleven original SVG files and original plotted-data records are unchanged through integration. The report’s 410 source blocks, twelve exact descriptions, complete worked prompt and seven same-page figure captions pass extraction checks. All 36 actual PDF pages were inspected in contact sheets, with all stimulus/result figures, the bibliography and appendices inspected at full page resolution. The approved subtitle, abstract and Section 7 are integrated. Neutral researcher naming is checked in the source and rendered report, including Appendix B.

All eleven gallery captions occur on their expected pages. Browser checks report zero outside text and zero text overlaps. See [`render_check.json`](render_check.json), [`pdf_check.json`](pdf_check.json) and [`../outputs/report_check.json`](../outputs/report_check.json). B1/C4 reproduction rights and publication decisions remain release gates, not completed clearances.

## Earlier portability evidence

The first eight-figure export passed 40 tests on Python 3.9.6 and 3.14.9. A clean copy rebuilt 37 artifacts byte-identically on 3.9.6 with network and original archive/repository reads denied. All eight original SVGs also matched on 3.14.9; numerical exports agreed at `1e-10`. These historical checks describe the original export, not a new clean-room rebuild of the integrated document tools. See [`portability_check.json`](portability_check.json).

## Public release images

B1 and C4 use replacement reproductions of the same accepted works. B1 is a public-domain-marked Commons scan; C4 is Steve C.’s unchanged gallery photograph, CC BY-NC-ND 2.0, used in this noncommercial collection. The report, guide, reading gallery and previews were rebuilt with those source bytes. Quantitative SVGs and numerical values are unchanged.
