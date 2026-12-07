# Where Does Taste Live?

**Anastasia Shmuckler & Errant · 2026**

*Aesthetic preferences in language models and the problem of making judgement teachable.*

**[Read the report online](https://nastyasilavetra-dot.github.io/where-does-taste-live/)** · [Download the 36-page PDF](report.pdf) · [Plain text](report.txt)

A controlled study of text-mediated aesthetic preference: base versus post-trained checkpoints, artist attribution, prompted personas, learned preference directions and attempted cross-model transport. The report integrates twelve source artworks and exact model-facing descriptions, seven numbered result figures, technical methods, a complete prompt, the quartet/target key and image credits. The approved abstract and Section 7 are included. All 62 tests pass; default reproduction collects no responses and trains no model.

## Licenses and image sources

Code is **[MIT](LICENSE)**. Original report text, research data and analytical figures are **[CC BY 4.0](LICENSE-CC-BY-4.0.txt)**. Third-party artworks and photographs keep their individual terms; see [NOTICE.md](NOTICE.md) and [the image credits](sources/artwork-credits.json).

B1 uses a public-domain-marked Commons scan. C4 uses an unchanged independent gallery photograph by Steve C. (`stevesunusual`), **CC BY-NC-ND 2.0**, in this noncommercial research collection. It includes the frame, wall and glare; the earlier conflicting reproduction is not bundled. The C4 image is excluded from our text/data/code licenses. Image replacements change neither stimulus identities nor the descriptions supplied to models.

## Version history and website updates

`main` carries the public research edition. The annotated tag `reading-draft-v1` preserves the original review edition before revision; the intermediate revision branch remains local. Rendered documents and required research inputs/outputs are intentionally versioned for exact recovery.

The responsive reading page is `index.html`; `report.html` is the self-contained print source. Both are generated from the same article by `python3 tools/render_report.py`. The reading page uses repository-local, lazy-loaded image assets and links back to GitHub and the PDF. GitHub Pages serves the root of `main` with `.nojekyll`; rebuild documents locally, commit the resulting artifacts, and push `main` to update the site. No paid inference or hosted rendering is involved.

## Reproduce the panel analyses

Python 3.9 or later; standard library only. From this directory:

```sh
python3 -m unittest discover -s tests -v
python3 -m analysis.reproduce
```

No installation, credentials, private archive, network or GPU is needed. The second command validates the complete data geometry, recomputes the open/API panels and headline intervention/transport outcomes, checks the retained numerical references and writes `outputs/`. It fails rather than silently accepting a reference mismatch. An alternate generated destination is supported with `--output PATH`.

Start with [`outputs/readout.txt`](outputs/readout.txt). The full numerical result is [`outputs/results.json`](outputs/results.json), its check summary is [`outputs/verification.json`](outputs/verification.json), and [`outputs/tables/`](outputs/tables/) contains tidy CSVs for figures and writing.

The new [`API sampling-reference table`](outputs/tables/api_noise_benchmark.csv) covers 232 persona, framing and attribution contrasts. It reports observed MAD alongside the expected MAD and 95th percentile of an exact conditional no-group-difference reference, preserving artwork pair and display order. Source IDs remain attached; assumptions are stated in methods. `analysis/api_noise.py` is standard-library-only and runs through the same reproduction command. The original 0.20 practical reference and historical numerical outputs remain unchanged.

## Read the report and reproduce its documents

`report.md` and `methods.md` are the writing sources. The PDF uses the current review plots, numbered 1–7 in reading order; their source-asset IDs are listed in the methods. Stimulus plates A–C are integrated on pages 4–6. Appendix A contains technical methods; Appendix B contains the complete prompt, quartet/target key and image credits. The accumulated literature register accounts for all thirty historical reading leads and contains thirty-five entries overall. Eighteen academic sources are selected for the report and methods, with Metabasis credited separately as the primary software method source. Each entry records its inspected version, reading scope, support and citation/context-only disposition; twelve contextual records have only-primary metadata/abstract checks. See [`sources/literature-notes.md`](sources/literature-notes.md), [`sources/literature.json`](sources/literature.json) and [`references.bib`](references.bib).

To rebuild the self-contained HTML, plain text and PDF using an existing local Chrome, `markdown-it-py` and `beautifulsoup4`, run `python3 tools/render_report.py`. These optional document dependencies are separate from the standard-library analysis; six document tests explicitly skip when those packages are absent. Report assembly also writes the matching reading gallery. The draft’s PDF/text-completeness and page-bound checks are recorded in [`outputs/report_check.json`](outputs/report_check.json).

### Integrated stimulus materials and standalone guide

The separate [six-page stimulus booklet](figures/stimuli/stimulus-guide.pdf) contains the twelve source artworks in three quartet plates, all twelve exact anonymous descriptions, one complete executed API prompt, the later quartet/target key and image credits. [HTML](figures/stimuli/index.html) and [text](figures/stimuli/stimulus-guide.txt) editions are alongside it. The same exact material is now integrated in the main reading edition, so the companion booklet is optional. Image-specific credits, replacement provenance and reuse terms are in [`sources/artwork-credits.json`](sources/artwork-credits.json).

```sh
python3 -m analysis.stimulus_guide
python3 tools/render_figures.py --figures figures/stimuli --pdf-name stimulus-guide.pdf
```

The builder uses repository-contained inputs and Python's standard library. The optional renderer uses existing local Chrome. All twelve descriptions and both parts of the worked prompt have been checked in the actual PDF; all six pages were visually inspected. Three guide/renderer checks cover this component; the full suite also covers the numerical panels, interventions and sampling reference.

## Review and reproduce the source figures

Read the [eleven-page reading-figure PDF](figures/wdtl-figures-review.pdf), or open the self-contained [HTML gallery](figures/index.html). It contains stimulus plates A–C, the seven result figures in report order and supporting persona figure S1. The original design diagram, superseded scatter and training-step figure remain reproducibility exports, outside the reading-gallery selection. All use white backgrounds, neutral sans-serif typography and restrained colour.

```sh
python3 -m analysis.figures
python3 -m analysis.open_baseline_figures
python3 tools/render_report.py
python3 tools/render_figures.py
```

Run this sequence after `analysis.reproduce`. The first two commands export SVG ingredients using only the standard library and local data. `render_report.py` performs final reading selection and preserves the original plotted-data records while assembling the current gallery. Running the ingredient exporter alone recreates its earlier eight-plot review, so rebuild the report before rendering the current gallery. Individual SVGs, unrounded data and the reading roster live in [`figures/`](figures/README.md). Chrome uses loopback HTML and blocks external resolution.

The earlier eight-figure candidate passed 40 tests on Python 3.9.6 and 3.14.9. The pre-stimulus-guide 45-test suite also passed on Python 3.9.6. A clean copy with network and original archive/repository reads denied rebuilt 37 generated files byte-identically on 3.9.6. All eight SVGs are also byte-identical on 3.14.9; full numerical exports agree at the existing `1e-10` tolerance. Original sequential float accumulation is explicit where exact sign flags depend on it. See [the portability check](figures/portability_check.json) and [render checks](figures/render_check.json).

## What is included

**Accepted open-weight displays:** [`figures/open-review/`](figures/open-review/README.md) contains a focused three-page PDF and gallery: a directly labelled F2 replacement, one family-ordered baseline-distance matrix, and within-quartet artwork probability profiles for all twelve open checkpoints. All open charts, including the legacy scatter and S1, now follow Gemma 31B/12B → Qwen 35B-A3B/4B → Mistral → Llama, with adjacent Base/Post entries; backend provenance remains in the technical metadata. Reproduce with `python3 -m analysis.open_baseline_figures`; optional rendering is `python3 tools/render_figures.py --figures figures/open-review`. These displays are accepted as report Figures 1–3 and appear in the consolidated gallery. Final integration and pagination are complete; the pre-stimulus-guide suite had 45 passing tests.

- Twelve open-weight checkpoints in six matched base/post pairs: Llama 3.1 70B, Qwen3.5 35B-A3B, Mistral Small 3.1 24B, Gemma 4 31B, Qwen3.5 4B and Gemma 4 12B.
- Eight API respondents: Claude Opus 4.6 and Sonnet 4.5; Gemini 3.1 Pro Preview and 3.7 Flash; GPT-5.6 Sol and Luna; DeepSeek v4.1 Flash 1017; Mistral Large 4.0. Exact recorded request/catalogue identities and settings are in `data/models.json`.
- 4,896 direct-score observations and 25,920 accepted API choices, with exact prompts, controlled descriptions, persona wording and source lineage.
- Newly reduced native base/post geometry and all 28 unordered API bare-profile comparisons, each within condition and across the blocked 54 cells.
- Score-level reproduction of the headline intervention/transport evidence from seventeen selected milestones through packet 94: 25,128 distinct saved score rows in 52 source-linked series, plus 6,120 Curator calibration forwards. Fitting, generalisation, property-wording effects, controls, transport verdicts and training-step selection are recalculated. Original analyses remain comparison references; vector cosines/map-fitting diagnostics remain retained auxiliary metadata. See [`experiments/README.md`](experiments/README.md).

## The distinctions that matter

The models chose between **text descriptions**, not images. Open-weight candidate log-probabilities and repeated deployed API choices are different measurements. Historical vLLM and later native Transformers cohorts remain explicitly separate. These comparisons do not isolate model size, architecture, openness or deployment type as causes.

Bare open-weight geometry uses paired logit margins; primary persona effects use arithmetic artwork-aligned probabilities. The original 0.20 persona MAD line is a practical reference, not a significance threshold. Order sensitivity is reported alongside preference movement, including the native Gemma A3 exclusion check.

Packet 94's own-five direction and the A4/C4 direction reached similar average human-preferred probabilities but disagreed by quartet. A4/C4 was not originally a human-taste training target: A4 was the researcher's choice; C4 was selected from the clean model's low ranking. The same seven quartets were used across successive intervention evaluations; the final own-five checkpoint was selected by training loss alone.

## Where to look

- [`SCOPE.md`](SCOPE.md): the current stage's data, analysis and acceptance contract.
- [`INTERVENTION_SCOPE.md`](INTERVENTION_SCOPE.md): the bounded headline recalculation contract.
- [`data/README.md`](data/README.md): schemas, estimands, units and exclusions.
- [`sources/register.json`](sources/register.json): archive-relative source lineage.
- [`sources/README.md`](sources/README.md): selection and reference-check rules.
- [`analysis/`](analysis/): portable reducers and reproduction entry point.
- [`NOTICE.md`](NOTICE.md): code provenance and publication boundary.

The archive curators `tools/export_archive.py` and `tools/export_interventions.py` are optional, read-only preparation tools requiring an explicit `--archive` path. They are not part of ordinary reproduction and refuse to overwrite existing data exports. There is deliberately no collection/training launch command in this package. The focused intervention readout is [`outputs/interventions_readout.txt`](outputs/interventions_readout.txt); its reference-check summary is [`outputs/intervention_verification.json`](outputs/intervention_verification.json).
