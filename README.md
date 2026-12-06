# Where Does Taste Live?

A controlled study of text-mediated aesthetic preference: base versus post-trained checkpoints, artist attribution, prompted personas, learned preference directions and attempted cross-model transport.

**Current state: full seven-section research draft, with verified analyses through packet 94.** Read the [PDF with seven figure plates and methods appendix](report.pdf), the [plain-text edition](report.txt), or the editable [report](report.md) and [methods](methods.md). The full draft is ready for Nastya’s reading and revision. Nothing in the default commands collects new responses or trains a model.

## Local revision history

The annotated tag `reading-draft-v1` preserves the original review edition before post-review revision: report and methods sources, the rendered PDF/HTML/text, figure assets, exported observations, numerical outputs and analysis code. Generated reading artifacts are intentionally versioned so the exact reviewed edition remains recoverable.

`main` retains that baseline. Revision work proceeds on `revision/reading-draft-v2`, with changes recorded in separate commits. To inspect the original report without changing the working tree:

```sh
git show reading-draft-v1:report.md
```

This is local version history; remote backup and publication are separate steps. Credentials, local environments and caches are excluded by `.gitignore`.

## Reproduce the panel analyses

Python 3.9 or later; standard library only. From this directory:

```sh
python3 -m unittest discover -s tests -v
python3 -m analysis.reproduce
```

No installation, credentials, private archive, network or GPU is needed. The second command validates the complete data geometry, recomputes the open/API panels and headline intervention/transport outcomes, checks the retained numerical references and writes `outputs/`. It fails rather than silently accepting a reference mismatch. An alternate generated destination is supported with `--output PATH`.

Start with [`outputs/readout.txt`](outputs/readout.txt). The full numerical result is [`outputs/results.json`](outputs/results.json), its check summary is [`outputs/verification.json`](outputs/verification.json), and [`outputs/tables/`](outputs/tables/) contains tidy CSVs for figures and writing.

## Read the report and reproduce its documents

`report.md` and `methods.md` are the writing sources. The PDF uses the current review plots, numbered 1–7 in reading order; their source-asset IDs are listed in the methods. Source artwork plates and any remaining figure-presentation revisions remain separate from this writing draft. Four academic references were checked against their source passages and a second bibliographic source; Metabasis is credited separately as the primary software method source. See [`sources/literature-notes.md`](sources/literature-notes.md) and [`references.bib`](references.bib).

To rebuild the self-contained HTML, plain text and PDF using an existing local Chrome, `markdown-it-py` and `beautifulsoup4`, run `python3 tools/render_report.py`. These optional document dependencies are separate from the standard-library analysis. The draft’s PDF/text-completeness and page-bound checks are recorded in [`outputs/report_check.json`](outputs/report_check.json).

## Review and reproduce the source figures

Read the [eight-page figure PDF](figures/wdtl-figures-review.pdf), or open the self-contained [HTML gallery](figures/index.html). Six main figures cover design, open checkpoints, API baseline profiles, context/order effects, preference learning and transport. Two supporting figures cover open-model persona sensitivity and saved training steps. All use a white background, neutral sans-serif typography and restrained colour.

```sh
python3 -m analysis.figures
```

Run this after `analysis.reproduce`. SVG generation uses only the standard library and local exported data. Individual SVGs, exact unrounded plotted values and captions live in [`figures/`](figures/README.md). Optional PDF/PNG rendering uses an existing local Chrome: `python3 tools/render_figures.py`; the renderer serves loopback HTML and requires no external service or package installation.

The earlier eight-figure candidate passed 40 tests on Python 3.9.6 and 3.14.9. The current 45-test suite also passes on Python 3.9.6. A clean copy with network and original archive/repository reads denied rebuilt 37 generated files byte-identically on 3.9.6. All eight SVGs are also byte-identical on 3.14.9; full numerical exports agree at the existing `1e-10` tolerance. Original sequential float accumulation is explicit where exact sign flags depend on it. See [the portability check](figures/portability_check.json) and [render checks](figures/render_check.json).

## What is included

**Open-weight revision candidates:** [`figures/open-review/`](figures/open-review/README.md) contains a focused three-page PDF and gallery: a directly labelled F2 replacement, one family-ordered baseline-distance matrix, and within-quartet artwork probability profiles for all twelve open checkpoints. All open charts, including the legacy scatter and S1, now follow Gemma 31B/12B → Qwen 35B-A3B/4B → Mistral → Llama, with adjacent Base/Post entries; backend provenance remains in the technical metadata. Reproduce with `python3 -m analysis.open_baseline_figures`; optional rendering is `python3 tools/render_figures.py --figures figures/open-review`. Other agreed figure revisions remain pending; the current full suite has 45 passing tests.

- Twelve open-weight checkpoints in six matched base/post pairs: Llama 3.1 70B, Qwen3.5 35B-A3B, Mistral Small 3.1 24B, Gemma 4 31B, Qwen3.5 4B and Gemma 4 12B.
- Eight API respondents: Claude Opus 4.6 and Sonnet 4.5; Gemini 3.1 Pro Preview and 3.7 Flash; GPT-5.6 Sol and Luna; DeepSeek v4.1 Flash 1017; Mistral Large 4.0. Exact recorded request/catalogue identities and settings are in `data/models.json`.
- 4,896 direct-score observations and 25,920 accepted API choices, with exact prompts, controlled descriptions, persona wording and source lineage.
- Newly reduced native base/post geometry and all 28 unordered API bare-profile comparisons, each within condition and across the blocked 54 cells.
- Score-level reproduction of the headline intervention/transport evidence from seventeen selected milestones through packet 94: 25,128 distinct saved score rows in 52 source-linked series, plus 6,120 Curator calibration forwards. Fitting, generalisation, property-wording effects, controls, transport verdicts and training-step selection are recalculated. Original analyses remain comparison references; vector cosines/map-fitting diagnostics remain retained auxiliary metadata. See [`experiments/README.md`](experiments/README.md).

## The distinctions that matter

The models chose between **text descriptions**, not images. Open-weight candidate log-probabilities and repeated deployed API choices are different measurements. Historical vLLM and later native Transformers cohorts remain explicitly separate. These comparisons do not isolate model size, architecture, openness or deployment type as causes.

Bare open-weight geometry uses paired logit margins; primary persona effects use arithmetic artwork-aligned probabilities. The original 0.20 persona MAD line is a practical reference, not a significance threshold. Order sensitivity is reported alongside preference movement, including the native Gemma A3 exclusion check.

Packet 94's own-five direction and the A4/C4 direction reached similar average human-preferred probabilities but disagreed by quartet. A4/C4 was not originally a human-taste training target: A4 was Nastya's choice; C4 was selected from the clean model's low ranking. Repeatedly inspected held-out quartets are not an untouched confirmatory test.

## Where to look

- [`SCOPE.md`](SCOPE.md): the current stage's data, analysis and acceptance contract.
- [`INTERVENTION_SCOPE.md`](INTERVENTION_SCOPE.md): the bounded headline recalculation contract.
- [`data/README.md`](data/README.md): schemas, estimands, units and exclusions.
- [`sources/register.json`](sources/register.json): archive-relative source lineage.
- [`sources/README.md`](sources/README.md): selection and reference-check rules.
- [`analysis/`](analysis/): portable reducers and reproduction entry point.
- [`NOTICE.md`](NOTICE.md): code provenance and publication boundary.

The archive curators `tools/export_archive.py` and `tools/export_interventions.py` are optional, read-only preparation tools requiring an explicit `--archive` path. They are not part of ordinary reproduction and refuse to overwrite existing data exports. There is deliberately no collection/training launch command in this package. The focused intervention readout is [`outputs/interventions_readout.txt`](outputs/interventions_readout.txt); its reference-check summary is [`outputs/intervention_verification.json`](outputs/intervention_verification.json).
