# Selected related-work verification

Checked 2026-12-06. **Four papers passed bibliographic and passage checks; Metabasis is credited separately as a primary software method source.** Independent bibliographic confirmation was not found for the software project. This is a compact citation note, not a survey or a replication. Supported sentences below have been checked against the quoted source passages; all five passages matched the retrieved text (PDF line-wrap normalization only where noted). Official arXiv BibTeX for all four papers and the project's suggested software BibTeX are preserved verbatim in `literature.json`.

**Year convention:** cite the inspected-version year returned by arXiv BibTeX. The first two papers began in 2025 but their inspected versions are from 2026; those dates are not interchangeable. Use version-pinned links to avoid citation drift. No novelty, first-dataset, or state-of-the-art claims are adopted.

## 1. Improving User Interface Generation Models from Designer Feedback

- **Authors:** Jason Wu; Amanda Swearngin; Arun Krishna Vajjala; Alan Leung; Jeffrey Nichols; Titus Barik. **Citation year:** 2026.
- **Read:** `2509.16779v2`, dated 2026-02-16; [inspected text](https://arxiv.org/html/2509.16779v2).
- **Canonical URL:** https://arxiv.org/abs/2509.16779
- **First submitted:** 2025-09-20.
- **Identity:** passed with name variant. [Crossref publisher-deposited metadata](https://api.crossref.org/works/10.1145/3772318.3791567) corroborates title, six-author order (one spelling variant), publication year 2026, publisher DOI 10.1145/3772318.3791567.

**Supported sentence:** Wu and colleagues turn designers’ comments, sketches, and direct revisions into preference data for training UI-generation models.

**Supporting passage — Figure 1 caption:**

> First, we conducted on-policy sampling by generating UI samples using a code LLM. Next, designers employed familiar workflows such as commenting, sketching, and direct revisions to fix design flaws and make improvements. Using the resulting preference dataset, we fine-tuned the code LLM to increase the relative probability of generating code that resembles the improved UIs over code that resembles the original UIs.

**Caution:** arXiv names **Arun Krishna Vajjala**; Crossref instead records given name **Arun**, family name **Krishnavajjala**. Preserve the arXiv author spelling for this citation; do not silently normalize it. The exact title, author order, and publisher DOI otherwise identify the same work.

## 2. Structured Visualization Design Knowledge for Grounding Generative Reasoning and Situated Feedback

- **Authors:** Péter Ferenc Gyarmati; Dominik Moritz; Torsten Möller; Laura Koesten. **Citation year:** 2026.
- **Read:** `2512.20306v3`, dated 2026-06-11; [inspected text](https://arxiv.org/html/2512.20306v3).
- **Canonical URL:** https://arxiv.org/abs/2512.20306
- **First submitted:** 2025-12-23.
- **Identity:** passed. [DBLP independent bibliographic index](https://dblp.org/rec/journals/corr/abs-2512-20306.html) corroborates exact title, complete author order, arXiv ID, initial year 2025.

**Supported sentence:** Gyarmati and colleagues represent visualization expertise as guidelines that record the context, exceptions, and sources behind advice, informed by an expert study of situated design judgement.

**Supporting passage — Abstract:**

> An expert study (N=18) indicates that practitioners routinely adapt heuristics to situational factors such as audience and communicative intent. To capture this reasoning, guideline sections specify not only the advice but also the contexts in which it applies, the exceptions that invalidate it, and the sources from which it derives.

**Caution:** the retrieved landing-page abstract says **744** guidelines, but the pinned v3 HTML says **781** and includes a larger evaluation. The sentence above relies on the matching contextual-guidance claim, not either count. DBLP retains the initial-preprint year 2025; official v3 BibTeX uses 2026.

## 3. DesignPref: Capturing Personal Preferences in Visual Design Generation

- **Authors:** Yi-Hao Peng; Jeffrey P. Bigham; Jason Wu. **Citation year:** 2025.
- **Read:** `2511.20513v1`, dated 2025-11-25; [inspected text](https://arxiv.org/html/2511.20513v1).
- **Canonical URL:** https://arxiv.org/abs/2511.20513
- **First submitted:** 2025-11-25.
- **Identity:** passed. [Hugging Face paper index (bibliographic header, not generated summary)](https://huggingface.co/papers/2511.20513) corroborates exact title, complete author order, date 2025-11-25, arXiv ID.

**Supported sentence:** DesignPref documents substantial disagreement among professional UI designers and finds that majority-aggregated judge models need not reflect an individual designer’s preferences.

**Supporting passage — Abstract:**

> We found that among trained designers, substantial levels of disagreement exist (Krippendorff’s alpha = 0.25 for binary preferences). Natural language rationales provided by these designers indicate that disagreements stem from differing perceptions of various design aspect importance and individual preferences. With DesignPref, we demonstrate that traditional majority-voting methods for training aggregated “judge” models often do not accurately reflect individual preferences.

**Caution:** this is evidence about the sampled UI-design comparisons, not a universal measure of agreement about art. The Hugging Face bibliographic header, not its generated summary, supplies the identity check.

## 4. Venus: Benchmarking and Empowering Multimodal Large Language Models for Aesthetic Guidance and Cropping

- **Authors:** Tianxiang Du; Hulingxiao He; Yuxin Peng. **Citation year:** 2026.
- **Read:** `2602.23980v1`, dated 2026-02-27; [inspected text](https://arxiv.org/pdf/2602.23980v1).
- **Canonical URL:** https://arxiv.org/abs/2602.23980
- **First submitted:** 2026-02-27.
- **Identity:** passed. [DBLP independent bibliographic index](https://dblp.org/rec/journals/corr/abs-2602-23980.html) corroborates exact title, complete author order, year 2026, arXiv ID.

**Supported sentence:** Venus operationalizes photographic aesthetic guidance as identifying visual problems and offering actionable shooting or post-editing advice, rather than only assigning a score.

**Supporting passage — Section 3, A New Dataset and Benchmark: AesGuide (PDF line-wrap hyphens removed):**

> AesGuide has two key features: (1) Issue Identification. Each photo is paired with professional critiques identifying aesthetic issues such as poor composition, lighting imbalance, or exposure errors. (2) Shooting Guidance. Each photo is further accompanied by actionable guidance for shooting or post-editing.

**Caution:** [the author project](https://github.com/PKU-ICST-MIPL/Venus_CVPR2026) also confirms the title, authors and paper link. Labels combine model refinement and expert review; do not call them wholly unaided photographer-authored labels. The project warns that third-party evaluation services no longer reliably expose the stated `gpt-3.5-turbo` backend. No comparative-performance claim is needed here.

## 5. metabasis: steering-vector transport between language models

- **Authors:** Luxia. **Citation year:** 2026.
- **Read:** `9ea87e57c30237f8864644259d6b9214d9c5a5c4`, dated 2026-12-02; [inspected text](https://raw.githubusercontent.com/LuxiaSL/metabasis/9ea87e57c30237f8864644259d6b9214d9c5a5c4/README.md).
- **Canonical URL:** https://github.com/LuxiaSL/metabasis
- **Identity:** blocked independent confirmation. The title and author above are the README’s citation recommendation. GitHub commit metadata pins the inspected snapshot but is not independent confirmation. Exact repository/title identification searches found no independent bibliographic record; keep the project’s primary software credit separate from the four cross-checked academic references.

**Supported sentence (primary-source software description):** The metabasis README describes translating steering vectors between language-model residual spaces using a rank-limited Procrustes alignment of per-model PCA coordinates.

**Supporting passage — README, The pipeline, step 4:**

> An orthogonal rotation (with an optional isotropic scale) between the two models' PCA coordinates: one map per model. In the full residual space the map is rank-limited: directions outside the PCA spans are projected away, so it is not an invertible change of basis.

**Caution:** source-description support is not independent validation of results. No code or experiment was run. The rank-limited map is explicitly not an invertible change of basis.

## Boundaries and retrieval issues

These sources support distinctions between aggregate preferences, individual preferences, situated professional advice, and representation translation. None of the checked passages establishes that professional visual taste is a single shared latent direction or that aesthetic preferences transfer between models.

The ACM page could not be extracted; its publisher-deposited Crossref record was retrieved successfully instead. Direct DBLP BibTeX retrieval returned anti-bot HTML; official arXiv BibTeX succeeded. The metabasis block is the only failed independent identity check and is retained transparently rather than silently replaced by another steering-transfer paper. No experiments, model calls, credentials, commits, or publication were performed.
