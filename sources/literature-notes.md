# Accumulated reading register and selected related work

Historical reconciliation checked 2026-12-07. The register now accounts for **30 distinct historical reading leads**. Four were already present; 26 were recovered into the existing catalogue. `literature.json` is the single machine-readable authority for all 35 entries, their origins, version-specific metadata, retrieved BibTeX, supporting passages and selection decisions.

The manuscript and methods cite **18 academic sources**, with Metabasis credited separately as the primary software method source. The other 16 entries remain visible as contextual reading rather than being silently lost or added indiscriminately to the manuscript. `references.bib` contains the selected sources’ provider-emitted entries, including the methodological sources missing from its earlier five-entry edition.

## Historical coverage

The bounded scan covered 273 human-readable project research files. Direct scholarly identifiers, the empirical-aesthetics DOI/book leads, and the equivalent PMC/PubMed/publisher links resolve to the following source records:

- `02-literature_map_1.txt`
- `06-formal_aesthetic_preference_literature_addendum.txt`
- `07-revised_construct_and_stimulus_proposal.txt`
- `83-wdtl_qwen_seven_quartets_six_arms_v1/Qwen-taste-handoff.txt`
- `synthesis/argument-to-evidence-map.md`
- `synthesis/argument-to-evidence-map.txt`

Repeated links and the two synthesis editions are deduplicated by paper identity. Every recovered lead has an archive-relative origin and an explicit selection reason. No historical identifier is missing from the register. This is coverage of the available project reading trail, not a systematic review of every reference cited inside its papers.

## Reading and verification scope

All 10 newly cited sources were checked against relevant body passages and corroborating bibliographic records. The remaining contextual leads were read at the scope stated in each record. Twelve contextual entries have primary metadata/abstract checks only and are explicitly ineligible for manuscript promotion without further checks. External indexes, author pages and project sites corroborate bibliographic identity; they do not independently validate reported findings.

The parent checked **78 new literal passage matches** against fetched source text, then limited the added manuscript sentences to what those passages support. Source-to-claim judgement is separate from literal matching. Existing selected sources retain their prior checks. No new model experiment or replication was run.

## Restored load-bearing citations

- **A model of aesthetic appreciation and aesthetic judgments (2004)** — Cited in report §1.1: broader cognitive/affective account explains why formal preference is a scoped target.
- **Aesthetic preference for art can be predicted from a mixture of low- and high-level visual features (2021)** — Cited in report §1.1: feature-based prediction of human liking and individual differences motivate the scoped formal comparison.
- **Empirical investigation of the elements of composition in paintings: a painting as stimulus (2014)** — Cited in report §1.1: taxonomy distinguishes pictorial elements, composition and semantic organization.
- **The neural time course of art perception: An ERP study on the processing of style versus content in art (2011)** — Cited in methods: human ERP classification supplies a historical motivation for controlling subject matter; no text-model timing claim.
- **Zooming in on style: Exploring style perception using details of paintings (2023)** — Cited in report §1.1: fixed-motif apple details are a visual style-perception precedent for subject matching.
- **Tastes without distinction: silicon samples and the synthetic construction of tastes (2026)** — Cited in report §1: demographic survey surrogacy is a different target from a model’s own controlled choice profile.
- **Utility Engineering: Analyzing and Controlling Emergent Value Systems in AIs (2025)** — Cited in report §1: probabilistic forced pairwise preferences over textual outcomes supply a measurement predecessor.
- **Visual Aesthetic Benchmark: Can Frontier Models Judge Beauty? (2026)** — Cited in report §1: expert-aligned selection among visual candidate sets supplies a nearby evaluation target.
- **AesBiasBench: Evaluating Bias and Alignment in Multimodal Language Models for Personalized Image Aesthetic Assessment (2025)** — Cited in report §1: demographic conditioning and alignment to human aesthetic labels supply a nearby contextual-evaluation target.
- **Learning Cross-Model Activation Alignments with Explicit Many-to-Many Layer Maps (2026)** — Cited in report §6: jointly learned layer/feature alignment and demonstrated intervention transfer position the tested fixed PCA/Procrustes mapping.

The BibTeX export normalizes trailing line whitespace for Git; exact provider responses remain unchanged in `literature.json`.

The new material is confined to the introduction, construct/design explanation, a short methods motivation and the transport background. Section 7 and all empirical findings are retained. The human-aesthetics sources motivate the instrument; the text-described quartet design is our adaptation.

## Contextual reading retained

- **Beyond Mimicry: Preference Coherence in LLMs** (`2511.13630`; abstract) — Retained in the historical register: AI-specific trade-off coherence is broader context; the report makes no general coherence claim requiring this citation.
- **Probing the Preferences of a Language Model: Integrating Verbal and Behavioral Tests of AI Welfare** (`2509.07961`; abstract) — Retained in the historical register: welfare measurement is outside this report’s empirical question; preserve the authors’ positive proxy hypothesis and uncertainty together.
- **Are Large Language Models Consistent over Value-laden Questions?** (`2024.findings-emnlp.891`; abstract) — Retained in the historical register: value-survey consistency gives contextual motivation, not a result about aesthetic base/post effects.
- **AesBench: An Expert Benchmark for Multimodal Large Language Models on Image Aesthetics Perception** (`2401.08276`; abstract) — Historical context for expert-labeled multimodal aesthetic evaluation; the abstract concerns model judging against expert criteria, not model-native taste.
- **AesExpert: Towards Multi-modality Foundation Model for Image Aesthetics Perception** (`2404.09624`; abstract) — Historical context for human-feedback aesthetic instruction tuning and multimodal aesthetic perception.
- **ArtiMuse: Fine-Grained Image Aesthetics Assessment with Joint Scoring and Expert-Level Understanding** (`2507.14533`; abstract) — Historical context for expert-curated, fine-grained aesthetic assessment and joint scoring/understanding.
- **Can MLLMs Critique Like Humans? Evaluating Open-Ended Aesthetic Reasoning in Multimodal Large Language Models** (`2606.29689`; abstract) — Historical context for open-ended aesthetic critique style, selectivity, and the limits of similarity-based evaluation.
- **Enhancing Zero-shot Personalized Image Aesthetics Assessment with Profile-aware Multimodal LLM** (`2604.17233`; abstract) — Historical context for profile-conditioned prediction of an individual user’s aesthetic ratings.
- **Personalized Image Aesthetic Assessment via Preference-rich Sample Mining and Cohort Merging** (`2607.15752`; abstract) — Historical context for preference-rich sample mining and cohort-based personalized aesthetic prediction.
- **AI Outperforms Humans in Personalized Image Aesthetics Assessment via LLM-Based Interviews and Semantic Feature Extraction** (`2605.14761`; abstract) — Historical context for eliciting a target user’s aesthetic preferences to predict image ratings.
- **Whose Opinions Do Language Models Reflect?** (`2303.17548`; abstract) — Historical context for demographic steering limits and the distinction between prompted policy and real group opinions.
- **When Preferences Fail to Become Incentives: A Utility-Behavior Gap in Large Language Models** (`2606.22974`; abstract) — Historical context for separating elicited choice structure from claims about motivation or incentive value.
- **Reinforcement Learning Can Amplify Emergent Misalignment from Harmless Rewards** (`2605.31328`; abstract) — Historical context for how aesthetic reward signals can enter RL/emergent-misalignment studies, not evidence of intrinsic taste.
- **Are Economists Always More Introverted? Analyzing Consistency in Persona-Assigned LLMs** (`2025.findings-emnlp.603`; abstract) — Historical context for persona consistency varying with stereotypes, task structure, context, and model design.
- **The Prompt Makes the Person(a): A Systematic Evaluation of Sociodemographic Persona Prompting for Large Language Models** (`2025.findings-emnlp.1261`; abstract) — Historical context for prompt-formulation effects in sociodemographic persona simulations.
- **What Drives Representation Steering? A Mechanistic Case Study on Steering Refusal** (`2026.emnlp-main.79`; body) — Retained in the historical register: refusal-circuit discovery motivated an unrun mechanistic branch; the report does not present such an analysis.

These dispositions are editorial choices for this report, not rejections of the papers or claims that the broader questions are settled. The welfare paper’s positive proxy interpretation and uncertainty are both preserved in its source record.

## Corrections and version decisions

- **Locher:** the historical note uses 2015, the online date. Publisher/Crossref print metadata and provider BibTeX use **2014**, which is the manuscript citation year. The source record and provider BibTeX preserve the joined word “inpaintings”; the readable bibliography restores the historical word space explicitly recorded in `display_title_note`.
- **Ma and colleagues:** *Not-quite-human tastes* is the genuine v1 title for `2606.30085`, not a wrong identifier. The cited v2 is *Tastes without distinction: silicon samples and the synthetic construction of tastes*. Its model and sampling details changed, so the register keeps both the historical title and version-specific cautions. The manuscript uses only the shared research target.
- **Utility Engineering:** a NeurIPS 2025 publication is verified. The cited source is the inspected arXiv v2; its eleven-author record is kept separate from the ten-author proceedings manifestation and its provider BibTeX. The measurement precedent is forced pairwise elicitation and utility estimation; its fitted random-utility model is Thurstonian, not Bradley–Terry.
- **AesBiasBench:** the cited arXiv v1 and published EMNLP record are both retained. They differ in the rendering of Lai-Man/Lai Man Po. The benchmark includes artistic images in addition to its main image dataset; the report therefore distinguishes modality, target and conditioning, rather than claiming prior work only used photographs.
- **Visual Aesthetic Benchmark:** candidate sets contain two to six images. It is not labelled exclusively pairwise, and no identical-metric comparison between its human baseline and model three-permutation score is adopted.
- **Augustin and Zhao:** Augustin’s timing result concerns human content/style classification; Zhao’s outcome is perceived stylistic similarity. Neither is described as a direct liking result or as validation of our text instrument.
- **Other contextual corrections:** shorthand titles are expanded without erasing original labels. *Reinforcement Learning Can Amplify…* retains the provider’s “Can”. *Beyond Mimicry* has a rendered-HTML byline discrepancy, and Moore et al. report relative consistency overall. Neither is recruited to support an unqualified incoherence claim.

Citation years use the inspected manifestation: journal/print/proceedings year where that is the chosen source, or the provider’s inspected-version year for preprints. Source links are version-pinned when available. No novelty, first-dataset or state-of-the-art claims are adopted.

## Transport source separation

Metabasis remains the primary software credit for the implemented rank-limited PCA/Procrustes map; its lack of independent bibliographic confirmation is unchanged. MATCHA is a separate paper on learned input-dependent many-to-many layer/feature alignment and intervention transfer. Its success on its own tasks is not treated as an outcome on this study’s aesthetic bank. The refusal-mechanism paper is retained as the starting point for the historical mechanistic proposal, without implying that circuit discovery was performed here.

## Earlier selected-source notes

The following notes preserve the earlier eight academic-source checks and the separate software-source check. Their scope and retrieval issues refer to that earlier selection; the historical reconciliation above extends it.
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


## Step 5 — methodological predecessors

### Extracting Latent Steering Vectors from Pretrained Language Models

- **Authors:** Nishant Subramani; Nivedita Suresh; Matthew Peters. **Citation year:** 2022.
- **Inspected source:** https://aclanthology.org/2022.findings-acl.48.pdf; version 2022.findings-acl.48.
- **Identity check:** passed; https://api.crossref.org/works/10.18653/v1/2022.findings-acl.48.
- **Supported sentence:** Subramani and colleagues optimize a fixed-length activation vector by gradient descent while keeping the language model frozen.
- **Passage location:** Section 2.1, Steering Vectors. PDF line wrapping retained below.

> Our method works by adding a fixed-length vec-
> tor zsteer to the hidden states of a pretrained and
> frozen LM. For a desired target sentence, we ran-
> domly initialize zsteer and optimize it via gradient
> descent to maximize the likelihood of the model
> given the target sentence.

**Source-version notes:** The paper fits sentence-specific vectors; the present study fits one shared direction to multiple preference comparisons.

### Steering Language Models With Activation Engineering

- **Authors:** Alexander Matt Turner; Lisa Thiergart; Gavin Leech; David Udell; Juan J. Vazquez; Ulisse Mini; Monte MacDiarmid. **Citation year:** 2024.
- **Inspected source:** https://arxiv.org/pdf/2308.10248v5; version 2308.10248v5.
- **Identity check:** passed_with_version_difference; https://huggingface.co/papers/2308.10248.
- **Supported sentence:** Activation Addition derives a steering vector from the difference between activations on contrasting prompts, without optimizing the vector.
- **Passage location:** Abstract. PDF line wrapping retained below.

> ActAdd is lightweight: it does not require any machine
> optimization and works with a single pair of data points, which enables rapid
> iteration over steering.

**Source-version notes:** The title and author roster changed between versions. Cite inspected v5 with the retrieved 2024 BibTeX year, retaining the 2023 initial date separately.

### Steering Llama 2 via Contrastive Activation Addition

- **Authors:** Nina Rimsky; Nick Gabrieli; Julian Schulz; Meg Tong; Evan Hubinger; Alexander Turner. **Citation year:** 2024.
- **Inspected source:** https://aclanthology.org/2024.acl-long.828.pdf; version 2024.acl-long.828.
- **Identity check:** passed; https://api.crossref.org/works/10.18653/v1/2024.acl-long.828.
- **Supported sentence:** Contrastive Activation Addition averages residual-stream activation differences over positive/negative example pairs and adds the resulting vector during inference.
- **Passage location:** Abstract. PDF line wrapping retained below.

> CAA computes “steering vectors” by
> averaging the difference in residual stream acti-
> vations between pairs of positive and negative
> examples of a particular behavior, such as fac-
> tual versus hallucinatory responses. During in-
> ference, these steering vectors are added at all
> token positions after the user’s prompt with ei-
> ther a positive or negative coefficient, allowing
> precise control over the degree of the targeted
> behavior.

**Source-version notes:** Cite the published ACL author name Nina Rimsky; arXiv currently lists Nina Panickssery. Published BibTeX abbreviates the final author to Alexander Turner.

### Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions

- **Authors:** Pouya Pezeshkpour; Estevam Hruschka. **Citation year:** 2024.
- **Inspected source:** https://aclanthology.org/2024.findings-naacl.130.pdf; version 2024.findings-naacl.130.
- **Identity check:** passed; https://api.crossref.org/works/10.18653/v1/2024.findings-naacl.130.
- **Supported sentence:** Pezeshkpour and Hruschka show that reordering answer options changes LLM answers and measured multiple-choice performance.
- **Passage location:** Table 1 caption. PDF line wrapping retained below.

> Table 1: Zero-shot order sensitivity; all three LLMs display a notable level of sensitivity to the order of options
> across various benchmarks.

**Source-version notes:** Cite the 2024 proceedings version. Its numerical range differs from the 2023 preprint; the report adopts only the qualitative option-order finding.
