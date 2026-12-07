# Where Does Taste Live?

## Aesthetic preferences in language models and the problem of making judgement teachable

*Anastasia Shmuckler & Errant · Research report · 7 December 2026*

## Abstract

Language models can learn aesthetic choice patterns over written descriptions of artworks. We compared twelve open-weight checkpoints in six matched base/post-trained pairs and eight deployed API respondents, then trained preference directions inside frozen Qwen models. The models received text; one researcher supplied personal preferences after viewing artwork reproductions. Baseline choices differed across checkpoints, and roles, artist labels and option order could change the expressed preference. A direction learned in Qwen 4B acquired a recognisable preference for strong contrast, flat space, sharp transitions and drawn marks. It improved personal alignment on the first new-artwork bank, but the improvement did not persist on a broader bank, and later 4B personal-choice directions missed their recorded success criteria. In Qwen3.5-35B-A3B, a direction trained on five of the researcher’s choices raised mean probability assigned to her preferred items on seven evaluation quartets from 50.2% to 68.7%; a different-target control scored 44.0%. A direction trained on two works, only one of them her choice, reached a similar 68.8% average with different quartet-level outcomes. The tested mapping failed to transport the existing 4B direction into 35B, although direct learning in 35B succeeded. These results show that some taste can be taught and motivate a proposal for richer teaching material. Comparisons, edits and explanations could make clear when a preference holds and when it changes, with models helping people examine their judgement as well as learning from it.

## 1. Questions, stages and instrument

A model's answer to an aesthetic question can seem straightforward: show it alternatives and ask which it prefers. The answer becomes more interesting when we ask what remains stable. Does a model favour the same formal treatment after the alternatives change places? Does an artist's name alter the choice? Does asking it to think as a maker produce a different ordering from asking it to think as a curator? And can a preference be taught internally so that it reaches beyond the examples used in training?

The researcher supplied the personal preference judgements and collaborated on the study design and interpretation. She viewed artwork reproductions; the models received controlled descriptions. Throughout the report, “human-preferred” refers to her recorded choices and favoured tiers. Their qualifications are retained rather than converted into a complete ranking.

We first measured baseline preferences and changes associated with post-training, artist attribution and prompted roles. We then tested whether a preference could be taught by changing an internal activation while keeping the model's weights frozen. Later experiments examined new artworks, formal-property preferences, conflicting targets, personal choices and transport between models.

The central contribution is an empirical account of learned aesthetic preference patterns: what changes beyond the fitting examples, which formal tendencies recur, and which intended choices remain unlearned. Section 7 develops a proposal for making human judgement more teachable from these results.

[Utility Engineering (Mazeika and colleagues, 2025)](https://arxiv.org/html/2502.08640v2) uses forced pairwise choices over textual world-state outcomes to estimate model utilities. Human-surrogacy work asks whether demographic persona prompts reproduce people’s cultural tastes ([Ma and colleagues, 2026](https://arxiv.org/html/2606.30085v2)). Image-based aesthetic benchmarks compare model judgements with expert selections ([Visual Aesthetic Benchmark; Feng and colleagues, 2026](https://arxiv.org/html/2605.12684v1)) or with human aesthetic labels under demographic conditioning ([AesBiasBench; Li and colleagues, 2025](https://arxiv.org/html/2509.11620v1)). Our study follows a model’s expressed preference profile over fixed descriptions, then tests contextual change, internal learning and transport.

### 1.1 Controlled descriptions of artworks

The original instrument contained twelve artworks arranged in three quartets. Each quartet shared a subject and varied along a dominant formal dimension: apples for colour and light; portraits for mark-making and surface treatment; inland-water landscapes for composition and space. The descriptions preserved a common subject statement and used comparable levels of detail to express the formal differences.

The focus on formal treatment narrows a broader problem of art liking. Human liking can be partly predicted from combinations of low- and higher-level image attributes, with individual differences in their weights ([Iigaya and colleagues, 2021](https://doi.org/10.1038/s41562-021-01124-6)). [Leder and colleagues (2004)](https://doi.org/10.1348/0007126042369811) describe aesthetic appreciation as interacting cognitive and affective processing. We hold subject matter approximately constant to make comparisons of formal treatment more interpretable.

The formal groupings draw on [Locher’s (2014)](https://doi.org/10.1017/CBO9781139207058.013) distinction between pictorial elements, compositional organisation and semantic content. [Zhao and colleagues (2023)](https://doi.org/10.1167/jov.23.6.2) used cropped apple depictions from paintings to study style perception while holding the motif fixed. We adapted that matching logic to whole artworks represented through controlled descriptions.

Models chose between these descriptions. The text stayed fixed while we changed attribution, the respondent's role or the arrangement of the answer. The stimulus plates below show the twelve source works with their exact descriptions. A [complete saved prompt](#PROMPT), the [quartet/target key](#KEY) and [image credits](#CREDITS) appear in Appendix B.

We compared every pair within each quartet. Four artworks produce six pairs, giving eighteen pairs across the original bank. Each pair appeared in both display orders. Artist attribution had three conditions: anonymous, the correct artist, and a fixed permuted artist label. The same description therefore appeared under different attribution treatments.

“Bare” means responding without a persona instruction. Five prompted profiles supplemented it: Attentive Viewer, Maker, Caretaker, Collection Curator and Art History Professor. A persona asked the model to answer from that role's point of view. Attentive Viewer supplied a general framing comparison alongside the four professional roles. The main question stayed the same across these conditions.

The later intervention bank added portraits, horses and interiors, followed by flowers, violins, sea, streets, standing figures, Annunciations and nonfigurative compositions. The completed artwork bank contained 52 works in thirteen quartets. A separate diagnostic bank contained forty synthetic description pairs, covering five properties in two wordings across four carrier scenes. Each synthetic pair changed one property sentence.

![Stimulus plate A. Apples: source artworks and exact anonymous descriptions.](figures/stimuli/previews/stim-a.png)

![Stimulus plate B. Portraits: source artworks and exact anonymous descriptions.](figures/stimuli/previews/stim-b.png)

![Stimulus plate C. Inland-water landscapes: source artworks and exact anonymous descriptions.](figures/stimuli/previews/stim-c.png)

### 1.2 Measuring the artwork choice and the arrangement effect

Artwork IDs are separate from answer letters: A4 identifies Matisse's *Apples*, whether the prompt labels it A, B, X or Y. A preference for the artwork should follow it when its position changes. We therefore reversed display order and, in the later intervention tests, also changed which answer code identified each displayed option. Two orders crossed with three code mappings gave six arrangements per pair. A fitting target faced its three quartet opponents in eighteen arrangements.

Option-order sensitivity is a known measurement issue in multiple-choice LLM evaluation: [Pezeshkpour and Hruschka (2024)](https://aclanthology.org/2024.findings-naacl.130/) show that reordering options can change model answers and measured performance. Our arrangement checks track how aesthetic choices respond to those changes.

For open-weight checkpoints, we scored the two allowed answers directly. A conditional candidate probability gives one answer's share of the probability assigned to those two answers. Candidate mass is their combined share of the model's full output distribution; it records how much probability the model assigns to answering in the requested format.

For bare base/post comparisons, we separated content and position using the two display orders. The paired-logit content probability follows the same artwork across orders by combining the answers' log-probability differences. The position term measures the tendency to favour the first answer. A content score near 50% can coexist with strong positional responding. Persona summaries instead average artwork-aligned probabilities arithmetically across orders before comparing role and bare profiles; the two constructions have distinct definitions in the methods.

For API respondents, we collected five choices in each display order. Pair profiles use the resulting order-balanced choice frequencies. Each artwork consequently has thirty comparisons against its three quartet opponents in a given profile and attribution condition. In the intervention sections, an artwork wins an arrangement when its answer receives the higher conditional probability.

An artwork's within-quartet score summarises its comparisons with its three opponents. A stable pair keeps the same preferred artwork in both display orders; its reversal gap measures the difference between the two artwork-aligned probabilities. These order diagnostics accompany the preference summaries throughout the report.

Persona movement is measured by mean absolute difference (MAD) from the bare pair profile. Ten percentage points means that pair probabilities change by ten points on average, regardless of direction. The original 20-point MAD reference is a practical marker of a large profile change, rather than a significance threshold.

In the intervention tests, fitting asks whether the trained target receives the higher probability in each arrangement. Generalisation asks what changes outside those fitting comparisons. Personal alignment measures probability assigned to the researcher's recorded preferred items; a favourite-first count asks whether a recorded favourite leads its quartet, and a stable preferred edge requires it to beat a particular opponent in every arrangement. These measures can give different answers.

### 1.3 Models, execution and evidence

Open-weight checkpoints have downloadable model weights and were executed on cloud GPUs in this study. “Base” identifies the pretrained checkpoint; “Post” identifies its instruction-tuned or otherwise post-trained counterpart. The panel comprised matched versions of Gemma 4 31B and 12B, Qwen3.5 35B-A3B and 4B, Mistral Small 3.1 24B, and Llama 3.1 70B. The deployed panel comprised Claude Opus 4.6, Claude Sonnet 4.5, Gemini 3.1 Pro Preview, Gemini 3.7 Flash, GPT-5.6 Sol, GPT-5.6 Luna, DeepSeek v4.1 Flash 1017 and Mistral Large 4.0.

The behavioural panel contains 4,896 open-weight score observations and 25,920 accepted API choices. Downloadable checkpoints enabled direct scoring and matched base/post comparisons; APIs supplied repeated choices from the selected deployments. Historical open scoring used vLLM. Later Transformers/PyTorch execution exposed internal activations for collection and intervention. Those intervention experiments kept the model weights frozen.

The main narrative follows the scientific questions. Exact checkpoint identities, revisions, execution routes, scoring definitions and protocol amendments are documented in the [methods](methods.md) and exported metadata. The repository also contains the saved observations and CPU analyses used to reproduce the figures and headline results.

## 2. Open-weight models: baseline preferences and the effects of post-training

The open-weight panel compares preference profiles before and after post-training. Several base profiles stay close to neutral on this instrument, while Qwen3.5-35B-A3B already differentiates many comparisons. Answer-format support also changes: Gemma 31B's median probability mass on the two permitted answers rises from 33.7% in base to 98.7% in post under anonymous prompts. Such changes make instruction following a possible contributor to the base/post difference. Flat conditional profiles alone do not establish that a model lacks aesthetic preferences.

### 2.1 Gemma: strong scores, unstable artwork winners

Both Gemma base checkpoints have relatively flat content profiles. Their post-trained counterparts assign much more differentiated probabilities, and the two post-trained profiles diverge from each other as well.

The root mean square difference summarises matched base/post probability changes, giving more weight to larger changes. Across the 54 pair-by-attribution cells it is 36.1 percentage points for Gemma 31B and 28.0 for Gemma 12B. Their anonymous post-trained artwork summaries also diverge: Gemma 31B's leaders are van Gogh's apples (A3), Whistler's portrait (B4) and Kuindzhi's landscape (C2); Gemma 12B's are Manet's apples (A2), Manet's print (B2) and Shishkin's landscape (C3). Their baseline distance reaches 51.3 points, the largest in the combined twelve-checkpoint matrix.

Most Gemma pairs change their artwork winner when the options swap places. Gemma 31B post keeps the same anonymous winner in seven of eighteen pairs, with a median reversal gap of 86.7 points; Gemma 12B post has six stable pairs and an 81.2-point gap. The strong position dependence limits how confidently the order-adjusted leaders can be treated as stable artwork preferences.

Gemma also responds to role framing and attribution. In the 12B post checkpoint, Maker changes the anonymous arithmetic profile by 15.1 points, Caretaker by 22.2 and Curator by 21.1. Attentive Viewer alone changes it by 19.0 points. Correct artist labels move the paired bare profile by 37.9 points; permuted labels move it by 28.0.

### 2.2 Qwen: substantial profile continuity

Qwen shows much smaller base/post movement. The paired-profile root mean square difference is 6.7 points for 35B-A3B and 6.1 for 4B. The larger base checkpoint already has a differentiated anonymous profile: van Gogh's apples (A3), Gérôme's portrait (B3) and Shishkin's landscape (C3) lead their quartets. Its post-trained counterpart retains A3 as the apple leader and shifts the other quartet leaders to B4 and C2.

The anonymous 35B-A3B profile is relatively robust to reversal, with twelve stable pairs in base and thirteen in post. Its median order gap falls from 14.6 to 9.1 points. Qwen 4B has weaker pairwise separation and fewer stable winners: one of eighteen in base and four in post. Similar base/post averages therefore coexist with different degrees of arrangement robustness across the two sizes.

Persona effects are comparatively modest: Maker MAD is 5.6 points in the 35B post checkpoint and 3.9 in the 4B post checkpoint. The 4B anonymous bare profile also has weaker pairwise separation. We later used this model to ask whether a directly learned preference direction could change choices more than the tested role instructions did.

### 2.3 Mistral and Llama: stronger differentiation after post-training

Mistral Small 3.1 24B and Llama 3.1 70B both move from relatively flat base content profiles to more pronounced post-trained orderings. Their paired base/post differences are 20.6 and 24.2 points respectively. Both post-trained checkpoints retain the same anonymous artwork winner in fifteen of eighteen pairs.

Mistral post favours A1, B4 and C1 in the within-quartet summaries. Llama post favours A3, B4 and C2. Their agreement on the portrait leader sits alongside distinct apple and landscape profiles. Persona changes also differ: Maker moves Mistral's anonymous arithmetic profile by 6.5 points and Llama's by 15.4. Correct and permuted artist labels each produce mean paired-profile movements of roughly ten points in these post-trained checkpoints.

The measured base/post changes differ across families. Qwen's profiles move less than the other families', while the order checks distinguish Mistral and Llama's more stable post-trained choices from Gemma's largely position-dependent ones.

![Figure 1. Open-weight artwork profiles. Each cell averages the artwork's paired-logit content probabilities against its three quartet opponents. Base and Post rows are adjacent within family. The right-hand columns show stable-pair counts and median absolute reversal gaps.](figures/open-review/o2.svg)

![Figure 2. Matched base/post comparisons. Each row names an artwork pair, and each cell gives the probability assigned to its left-named artwork. Adjacent columns show the same comparison before and after post-training.](figures/open-review/f2r.svg)

![Figure 3. Open-weight baseline distances. Each cell gives the mean absolute difference between two checkpoint profiles over eighteen anonymous pairs, in percentage points. The matrix follows the same family order as the artwork profiles.](figures/open-review/o1.svg)

## 3. API respondents: shared baselines, divergent context responses

The deployed respondents add another view of preference structure. Their bare anonymous choices show considerable agreement, yet the same respondents react differently when the framing changes. A common starting preference can lead to markedly different persona-conditioned outcomes.

### 3.1 Shared quartet leaders, unequal pairwise agreement

Seven of the eight respondents rank A3 first in the apples quartet and B4 first in the portraits. DeepSeek is the exception, favouring Porter's apples (A1) and Bryullov's portrait (B1). The landscape leaders divide between C2 and C3: Sonnet and Gemini Flash favour C2, while the remaining respondents favour C3.

C4 is the clearest shared baseline result. Every respondent gives it zero wins in thirty anonymous bare comparisons. This makes C4 a useful case for examining how much context can change an initially unanimous judgement.

Some profiles are close across vendor families. Gemini Pro and Sol are the nearest anonymous pair, with a mean absolute distance of 5.0 points and a profile correlation of 0.971. Opus and Sol are also close, at 6.7 points. Mistral Large's closest anonymous profile is Gemini Pro, with an 11.7-point distance and a correlation of 0.907.

Shared quartet leaders do not imply agreement on every pair. The distance matrix in Figure 4 includes all twenty-eight respondent pairs rather than only the nearest examples.

![Figure 4. API baselines. Left: mean absolute distances over eighteen anonymous, order-balanced pair profiles. Right: within-quartet artwork win rates from thirty comparisons per item.](figures/f3.svg)

### 3.2 Personas reorganise choices to different degrees

Maker produces one of the most informative contrasts. Its mean absolute change from bare is 8.3 points for Opus and 13.9 for Luna. The corresponding changes are 34.4 for Sonnet, 32.2 for Gemini Pro, 32.8 for Gemini Flash, 28.3 for Sol, 26.1 for DeepSeek and 29.4 for Mistral Large.

The differences extend beyond Maker. Both Geminis and Mistral Large cross the original 20-point practical reference under all four substantive roles. Opus and Luna stay below it under each role. Sonnet combines a large Maker change with smaller Caretaker and Curator changes. Sol and DeepSeek have their own role-specific patterns.

An exact conditional sampling reference keeps each artwork pair and display order fixed and redistributes the saved answers between the compared groups under no context difference. All eight anonymous Maker movements exceed their reference 95th percentiles. For Opus, the observed 8.3-point movement compares with an expected reference MAD of 2.4 points and a 95th percentile of 3.9. For Mistral Large, the corresponding values are 29.4, 13.2 and 17.2 points. A smaller profile movement can therefore still exceed the movement typically produced under this sampling reference. The assumptions and full contrast table are specified in the methods.

Attentive Viewer helps separate general framing from more specific role effects. It changes Mistral Large by 22.2 points, whereas its changes in Opus and Sol are 7.2 points. Maker still differs from Attentive Viewer by 28.3 points in Sonnet and Gemini Pro, 24.4 in Sol, and 25.0 in DeepSeek. The Maker-versus-Attentive differences also exceed their conditional reference 95th percentiles in all eight respondents.

### 3.3 Caillebotte's rain landscape: rejected bare, dominant for one Maker

Under Maker, Gemini Pro selects Caillebotte's *The Yerres, Effect of Rain* (C4) in all thirty comparisons. Sol selects it twenty-four times, DeepSeek seventeen, Sonnet fourteen, Gemini Flash twelve, Mistral Large eleven and Opus five. Luna keeps it at zero.

One artwork description thus moves from unanimous bare rejection to outcomes spanning the full observed range. In Gemini Pro, the role instruction makes C4 dominate its quartet. In Luna, the original rejection persists.

DeepSeek supplies a particularly clear reversal. Against Kuindzhi's *The Dnieper in the Morning* (C2), C4 receives zero of five choices in each display order under bare prompts. Under Maker, it receives four of five in one order and five of five in the other. The changed artwork preference follows C4 when its position changes.

### 3.4 Personas also change order sensitivity

Order sensitivity also changes under personas. In Mistral Large, the mean anonymous reversal gap rises from 22.2 points under bare prompts to 58.9 under Maker. The count of pairs with the same strict artwork majority in both orders falls from fifteen to six. Its large persona movement therefore includes a substantial change in how presentation order affects the answer.

DeepSeek moves differently: its bare-to-Maker order gap falls from 34.4 to 28.9 points, and its stable-majority count rises from twelve to fourteen. The two respondents therefore show different observed changes in preference and order sensitivity.

Artist labels produce another substantial contextual effect. Under bare prompts, correct labels move the anonymous profile by 16.7 points in Opus, 26.1 in Sonnet, and between 17.2 and 22.8 in the remaining respondents. Permuted labels also move choices. The attribution condition changes the reading of the same formal description, and its effects depend on the respondent and the particular pair.

![Figure 5. API context effects. A shows persona MAD relative to bare; B shows the mean absolute display-order gap. C counts C4 wins under Maker against the bare reference. D shows bare-profile movement under correct and permuted artist labels.](figures/f4.svg)

## 4. Open-weight and API models: a common behavioural picture

Across both panels, aesthetic choice has several interacting components. Models respond to the formal treatment described in the options, to the interpretive stance requested in the prompt, to attribution, and to the arrangement of the response. The relative contribution of each component varies by checkpoint or deployment.

The open-weight panel makes training-stage differences especially visible. Qwen preserves much of its base profile, while Gemma, Mistral and Llama acquire more differentiated post-trained scores. The API panel makes context-sensitive reorganisation especially visible: some roles overturn an artwork ranking that all respondents shared under bare prompts.

The C2/C4 comparison makes the role effects concrete: the same descriptions of Kuindzhi's open landscape and Caillebotte's shallow water scene can change order when the requested role changes. Reversing their display positions checks whether the new preference follows the artwork.

The two panels use different read-outs: direct conditional probabilities for open checkpoints and repeated sampled choices for API deployments. We use each instrument to describe its own preference structure. Together they motivate the next stage: can we move from asking a model to adopt a stance to teaching a preference inside the model itself?

## 5. Interventions: learning a preference pattern

A preference direction is a vector added to one internal activation while the model's weights stay frozen. Training changes that vector to favour selected descriptions. We use “clean” for the same model without the added direction. This section separates fitting the selected choices, generalising to other comparisons and improving alignment with the researcher's recorded preferences.

Activation steering has both optimized and contrast-derived precedents. [Subramani, Suresh and Peters (2022)](https://aclanthology.org/2022.findings-acl.48/) optimize activation vectors while keeping the language model frozen. ActAdd ([Turner and colleagues, 2024](https://arxiv.org/abs/2308.10248v5)) computes a direction from activations on contrasting prompts; contrastive activation addition ([Rimsky and colleagues, 2024](https://aclanthology.org/2024.acl-long.828/)) averages activation differences over positive/negative example pairs. Our direct-learning experiments optimize one shared direction from artwork comparisons.

### 5.1 The extracted Curator direction failed calibration

The first internal steering construction used Gemma 12B and the Collection Curator role. We formed mean-difference activation directions from the persona contrast and tested whether adding a direction reproduced the role's movement while subtracting it opposed that movement.

The calibration evaluated 510 settings through 6,120 scoring passes through the model. Zero settings passed the joint add/subtract criterion. The method failed in this model under the tested settings, and the planned held-out tests did not run. We then turned to learning a direction directly from chosen comparisons.

### 5.2 Can direct learning fit two targets and change other choices?

In Qwen3.5-4B, the direction has 2,560 trainable components. It is inserted after block index 15, at the end of the common question and before the descriptions. The same vector is used across comparisons. For the joint A4/C4 direction, the usual size limit is half the clean activation's length at a designated calibration example; the methods specify that norm constraint.

The first joint targets were Matisse's *Apples* (A4), the researcher's apple choice, and Caillebotte's *The Yerres, Effect of Rain* (C4), selected because the clean model placed it last in its landscape quartet. “A4/C4” names this two-target teaching set; every comparison remains within a quartet.

An initial C4-only direction failed all six fitting comparisons using the original A/B answer labels. A second run with a larger size limit and additional answer-code mappings fitted C4 in all eighteen arrangements. On untrained apples and portraits, however, it favoured whichever artwork came first in all twenty-four comparisons using the original answer labels.

We then trained jointly on eighteen arrangements for each A4/C4 target: three quartet opponents, two display orders and three answer-code mappings. The learned direction fitted A4 in eighteen of eighteen arrangements, with mean target probability 80.5%, and C4 in seventeen, with mean target probability 66.2%. Manet's *Berthe Morisot* print (B2), absent from fitting, rose from nine to eighteen higher-scored arrangements. The intervention had changed choices in a third quartet.

The first evaluation on new portraits, horses and interiors showed a positive generalisation result: mean probability assigned to the researcher's preferred items rose from 47.40% to 58.15%. Random-direction controls did not reproduce that shift.

### 5.3 Does the alignment gain persist on a broader artwork bank? It did not

We next evaluated seven additional quartets: flowers, violins, sea, streets, standing figures, Annunciations and nonfigurative compositions. On this fresh bank, the original pooled-edge human-preference score changed from 49.33% to 49.42%. The model ranked a recorded favourite first in two of seven quartets under both clean and learned conditions. The probability score weights each preferred pair equally. The later comparisons in Figure 6 give each quartet equal weight.

The broader bank showed essentially no improvement in the recorded personal-alignment endpoint. The earlier positive result remained specific to its evaluation bank, prompting a separate test of the formal pattern the direction had learned.

### 5.4 What formal preferences did the direction learn?

The synthetic property tests compared descriptions differing in one property sentence. We tested contrast, colour, space, transitions and marks, with two wordings for each and four simple scene descriptions carrying each contrast. Display-order and answer-code arrangements were balanced as in the artwork tests.

A4/C4 shifted choices towards strong light/dark contrast, flat space, sharp transitions and drawn lines with hatching. These four directions survived rewording. Contrast shifted by 20.9 points in training-associated vocabulary and 11.1 under paraphrase; flat space by 10.3 and 13.0; sharp transitions by 23.4 and 27.2; drawn marks by 15.1 and 11.3 in its two wordings.

Colour behaved differently. The intervention shifted preference towards vivid, separated colour by 18.5 points in the training-associated wording, then by −10.3 points under paraphrase. Four property directions agreed across the two tested wordings; colour reversed.

Drawn marks are particularly informative because explicit drawing, line and hatching cues were absent from all eight apple and landscape descriptions used in the fitting comparisons, including the opponents. Their emergence suggests that the learned direction had acquired a broader association among formal treatments. The property profile also made earlier artwork outcomes easier to organise: the direction favoured a recognisable cluster of high-contrast, flat, sharp and drawn treatments.

### 5.5 Can a new target change one property or teach an exception?

We then tried to modify that profile. Replacing the landscape target C4 with the researcher's own Kuindzhi landscape (C2) moved the space preference towards depth. It also changed mark preferences and some transition effects. The target supplied a combination of formal relations, and the learned direction reflected several of them together.

Adding Menzel's *The Artist's Sitting Room in Ritterstrasse* (U3) reversed the space effect towards depth in both wordings while retaining the sharp and drawn directions. It also strengthened contrast: in the paraphrase wording, the shift relative to clean grew from 11.1 to 18.1 points. The colour-paraphrase shift changed from −10.3 to 0.4 points. The target changed several parts of the formal profile together.

We also added targets that pulled against the existing sharp, drawn pattern: Whistler's *Head of a Young Woman* (B4) and Fantin-Latour's *Portrait of a Woman* (P4). Each contrasting target won eight of eighteen fitting arrangements. B4 softened the transition preference across both wordings. P4 changed colour and transition preferences unevenly across wording. Neither run successfully fitted the contrasting target or produced the intended subject-dependent exception.

These attempts made a practical issue visible. A new artwork target carries several formal relations at once. Teaching it can reorganise the broader direction, and a condition that matters to the human may remain implicit in the examples.

### 5.6 Do directions fitted to the researcher's choices improve 4B alignment? Neither passed

The researcher's selections supplied a richer teaching set: Matisse's apples (A4), Manet's print (B2), Kuindzhi's landscape (C2), Martin's *Woman in Profile* (P3), Géricault's *Study of a Dapple Grey* (N4) and Schiele's interior (U1). We tested subsets of these choices rather than assuming that the original A4/C4 direction represented her taste.

C2 won eleven of eighteen arrangements when trained alongside A4 and B2, compared with fifteen when paired with A4 alone. Yet the three-choice direction recovered all three of the researcher's stated formal preferences, depth, sharp transitions and drawn marks, in both wordings. A six-choice direction ranked a recorded favourite first in five of seven evaluation quartets, but its mean human-preferred probability of 52.6% missed the predeclared 54.4% success bar.

“Own-five” is the same teaching set with C2 removed: A4/B2/P3/N4/U1. Its 54.3% mean evaluation score also missed the predeclared 54.4% bar, and Géricault's horse (N4) remained the weakest fitting target. Neither the six-choice nor the own-five 4B direction passed its personal-alignment rule.

The sea quartet revealed a more specific difficulty. The researcher's recorded favoured tier contained Roussel's *The Sea at Bognor* (S1) and Rehn's *Beach of Bass Rocks, Gloucester, Massachusetts* (S4), with no order between them. Adding S1 to the sharp direction yielded six wins out of eighteen fitting arrangements and softened the broader profile. Adding S4 shifted the profile towards greater sharpness. One plausible reading is that the model used S4's sharp wave crests to accommodate the target; the resulting behaviour continued to miss the intended soft-sea condition.

The 4B attempts fitted some choices and changed the broader formal profile, but they failed to improve personal alignment by the required amount or learn the intended sea exception. They leave open how much the difficulty came from the supplied examples, the learning recipe or the intervention itself.

### 5.7 Does direct learning work in 35B? The final own-five run passed

The larger-model experiments found a working intervention site at block index 19. A4/C4 then won all eighteen arrangements for each target. At the usual size limit, the direction also recovered the eight expected property/wording combinations: contrast, space, transitions and marks, each tested in two wordings.

We next trained the same own-five target set in Qwen3.5-35B-A3B in three successive development runs. The direction had 2,048 components and ninety fitting arrangements. The first run's saved final vector failed the fitting requirement and scored 54.3% on the common seven evaluation quartets. A second run with a lower learning rate also failed the fitting requirement and scored 51.2%.

The third run selected the vector with the lowest recorded training loss, at step 51, rather than the final step. It fitted all five targets in all eighteen arrangements each; their mean fitting probabilities ranged from 96.1% to 99.5%.

On the common seven evaluation quartets, the final mean probabilities assigned to the researcher's preferred items were:

- Clean model: **50.2%**.
- Own-five direction: **68.7%**.
- A4/C4 direction: **68.8%**.
- Different-taste direction, trained on Porter's apples and Shishkin's landscape (A1/C3): **44.0%**.

The own-five intervention satisfied the predeclared taste-specific rule: it cleared both the clean-model and different-taste comparisons. The different-taste direction learned its own targets and moved the evaluation preferences in the opposite overall direction. Which taste was taught mattered.

### 5.8 A4/C4 and own-five: similar means, different preferences

The A4/C4 direction learned two targets, only one of them the researcher's choice; own-five learned five of her selected targets. Both reached a similar average alignment on the seven evaluation quartets. Own-five raised the Annunciation score to 56.7%, compared with 24.4% under A4/C4, and the nonfigurative score to 92.4%, compared with 71.1%. It scored lower on violins, at 67.6% against 94.5%, and on sea, at 19.0% against 34.5%. Its flower, street and standing-figure scores were also lower.

Probability changes need not change the quartet winner. Morales's work (M3), the researcher's Annunciation choice, rose from last to second under own-five, but the anonymous *Annunciatie* (M4) remained first under both directions. In violins, A4/C4 placed the researcher's choice, Puni's violin (I2), first; own-five instead placed de Goeje's still life (I4) first. Both directions kept the same sea ranking, with the researcher's favoured items below the other two.

The ranking summaries also differ. Own-five placed a recorded favourite first in four of seven quartets, A4/C4 in five, and the clean model and A1/C3 in two each. The preferred item beat its opponent in every arrangement on six of twenty-two preference edges for own-five, seven for A4/C4, and one each for clean and A1/C3.

The final own-five run fitted all five targets and passed its recorded personal-alignment rule. A4/C4 achieved a nearly identical observed mean from fewer personal-choice targets. Teaching the five choices redistributed the learned preferences, with gains on some quartets and losses on others; it supplied no higher overall alignment score. The probability, ranking and robustness summaries make those differences visible.

![Figure 6. A compares own-five fitting in Qwen3.5-4B and 35B-A3B (18 arrangements per target). B averages human-preferred probability over seven quartets. C shows 4B A4/C4 shifts vs clean: positive favours the labelled side, negative its opposite. T/P denote training vocabulary/paraphrase; W1/W2 are marks wordings. Four directions agree across the two tested wordings; colour reverses. D separates the 35B quartets. Curator calibration yielded 0/510 qualifying settings.](figures/f5.svg)

## 6. Transporting a learned taste between models

Learning a direction in each model leaves a further question: can an existing direction be translated into another model and retain its behavioural effect? We tested this by carrying the Qwen 4B A4/C4 direction into Qwen 35B-A3B using a representation mapping adapted from [Metabasis](https://github.com/LuxiaSL/metabasis).

[MATCHA (Sudakov and colleagues, 2026)](https://arxiv.org/abs/2610.09058v1) jointly learns input-dependent many-to-many layer correspondences and a feature transformation, and tests transfer of activation-space interventions. Our experiment used a fixed, rank-limited PCA/Procrustes map to carry one existing aesthetic direction, as described below.

### 6.1 How was the source direction translated?

Both models read the same ordinary texts. Of eight hundred planned calibration texts, 791 met the usable-length condition. We recorded residual-state summaries in the 4B model and at twelve candidate depths in the 35B model. The mapping used 128 principal directions, an orthogonal rotation and one scale factor.

The mapping was fitted on calibration texts and evaluated on held-out texts. Its held-out r² ranged from roughly 0.46 to 0.56 across the candidate recipient layers. The original selection chose layer 29. We then mapped the learned 4B direction into the recipient space and set its size by the recipient's recorded activation-scale rule.

Random source directions travelled through the same procedure. A direction trained directly in the recipient supplied the “native” positive control. This separated the effect of translating an existing preference from learning a new preference in the recipient.

### 6.2 Direct recipient learning succeeded; transport failed

The original layer-29 native direction fitted A4 in twelve of eighteen arrangements and C4 in ten. We therefore tested the recipient at layer 19 with its usual size limit, at layer 19 with three times that limit, and at layer 29 with three times the limit.

All three revised native settings fitted A4 and C4 in every arrangement. At layer 19 with the usual limit, the native direction recovered eight of eight expected property cells. At layer 19 with the larger limit, it recovered six; at layer 29 with the larger limit, three. The intervention site strongly affected how fully the broader formal profile appeared.

Cosine measures directional alignment, with zero denoting orthogonal vectors and one identical orientation. In the original layer-29 comparison, where native fitting was incomplete, the translated/native cosine was 0.180 against a largest absolute random-null cosine of 0.070. In the revised settings where native fitting succeeded, those comparisons were 0.118 versus 0.088 at layer 19/usual size, 0.062 versus 0.073 at layer 19/triple size, and 0.104 versus 0.092 at layer 29/triple size. These are distinct setting-specific comparisons.

The translated direction's behavioural effects remained close to the mapped random controls. In the revised settings, its mean target-probability shifts stayed below one percentage point, and it recovered zero of the eight expected property cells. It failed the recorded target and property transfer rules in every tested setting.

Direct recipient learning established that the 35B model could learn the targets in the revised settings. The tested ordinary-text mapping still failed to carry over the source direction's behavioural effect. The negative result concerns that mapping, calibration data, intervention sites and sizes.

![Figure 7. A/B show target-probability shifts in 35B. Native learning fits a direction in 35B; the 4B direction and random source vectors are mapped into 35B. Boxed A/B points connect to magnifier C: the same mapped/random values on a −1 to 2 pp scale. D counts eight cells: contrast/space/transitions/marks × two wordings. A cell passes with all four scenes shifting as expected, mean shift ≥3 pp, and gain over random ≥3 pp. L19/L29 are layers; ×1/×3 are usual/triple norm limits.](figures/f6.svg)

## 7. Conclusion: learning taste and learning to teach it

Models can learn taste from examples. In Qwen 35B, a direction trained on five of the researcher’s choices raised the mean probability assigned to her preferred items on other tested quartets from 50.2% to 68.7%. A direction trained on different targets moved the average below the clean model’s. In Qwen 4B, property tests also revealed a recognisable formal preference extending beyond the fitting works, including sharp transitions and drawn marks.

What the models learned was uneven. The two-target and own-five directions in 35B reached almost identical average agreement while favouring different works. Both continued to place the researcher’s sea favourites below the other options. A model could become a better match on average and still miss a choice that mattered to the person. These mismatches raise a question about the material we use to teach taste: what does a favourite tell the learner, and what does it leave open?

### 7.1 What a favourite leaves open

Choosing one painting over another leaves several explanations possible. We might like its sharp edges, accept them because of something else in the picture, or value what they do in this particular composition. A handful of favourites can fit many accounts of a person’s taste. The distinction between those accounts matters when they lead to different choices on the next picture.

A brief questionnaire gave us a small example of this gap. Before the property tests, the researcher chose “Sharp: crisp, hard edges between areas” when asked about pictures of the same subject, with “It depends” also available. She had already seen a guess about the learned direction’s preferences. That general answer left the intended soft-sea preference unstated. A short account of taste can leave out conditions that matter to particular choices.

Adding a sea favourite to the 4B fitting set changed the broader formal profile without teaching the intended exception. An artwork supplies several cues together; selecting it does not specify which cue matters, or when. The experiments leave open how much of the difficulty came from those examples, the training recipe or the single-direction intervention. Our proposal is to work on the teaching material itself, alongside the way the model learns from it.

### 7.2 Making judgement teachable

This work begins with questions a person can answer by comparing pictures: what would you preserve, what would you change, and what change would make you choose the other one? An edit can make a distinction visible before we have good words for it. A counterexample can show where an otherwise useful rule stops helping.

Visual practitioners have ways of doing this. Photographers compare crops and lighting decisions; designers revise spacing and hierarchy; painters work through edges, colour and depth. Explaining these decisions takes time and skill. The teaching material can carry some of that work through comparisons, revisions and accounts of why one treatment works here.

Recent research offers practical starting points. [Wu and colleagues (2026)](https://arxiv.org/abs/2509.16779v2) turn designers’ comments, sketches and revisions into preference data. [DesignPref (Peng, Bigham and Wu, 2025)](https://arxiv.org/abs/2511.20513v1) examines individual design preferences that aggregate judgements can miss. [Gyarmati and colleagues (2026)](https://arxiv.org/abs/2512.20306v3) record design advice with its contexts and exceptions, while [Venus (Du, He and Peng, 2026)](https://arxiv.org/abs/2602.23980v1) connects photographic problems to shooting and editing guidance. These approaches give us ways to preserve more of a judgement than the winning option alone.

### 7.3 Learning in both directions

We propose using a model as a participant in this work. It could compare a person’s choices, suggest an explanation and ask for an example that would test it. The person could correct the explanation through another choice, a revision or a demonstration. The model’s mistakes could help identify a distinction that the teaching material had left unclear.

The account would need checking against further choices. A neat explanation can miss what matters just as easily as a learned direction can. But developing and correcting that account could be valuable to both participants: the model receives more useful teaching material, and the person has an opportunity to understand their own decisions better.

**Could teaching models aesthetic judgement also become a method for discovering how our own judgement is organised?**

---

## Data, methods and reproduction

The [methods](methods.md) describe the instruments, intervention settings, evaluation rules and study scope. Exact model identities and revisions are in [`data/models.json`](data/models.json); prompts and stimulus descriptions are in [`data/`](data/README.md). The principal machine-readable reductions are [`outputs/results.json`](outputs/results.json), with figure-ready tables in [`outputs/tables/`](outputs/tables/). Source lineage is indexed in [`sources/register.json`](sources/register.json) and the intervention input register.

From the repository root, `python3 -m analysis.reproduce` rebuilds the headline analyses from the exported observations. `python3 -m analysis.figures` and `python3 -m analysis.open_baseline_figures` rebuild the SVG figure assets. The documented reproduction path runs on CPU with Python's standard library.

The report text and original research data are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); code is licensed MIT. Third-party artwork images retain their individual terms in Appendix B3. In particular, C4’s unchanged gallery photograph is CC BY-NC-ND 2.0 and is included in this noncommercial research collection, separately from the open text/data license.

## Selected related work

M. Dorothee Augustin; Birgit Defranceschi; Helene K. Fuchs; Claus-Christian Carbon; Florian Hutzler. (2011). *The neural time course of art perception: An ERP study on the processing of style versus content in art*. Neuropsychologia. [doi:10.1016/j.neuropsychologia.2011.03.038](https://doi.org/10.1016/j.neuropsychologia.2011.03.038).

Tianxiang Du; Hulingxiao He; Yuxin Peng. (2026). *Venus: Benchmarking and Empowering Multimodal Large Language Models for Aesthetic Guidance and Cropping*. [arXiv:2602.23980v1](https://arxiv.org/abs/2602.23980v1).

Yichen Feng; Yuetai Li; Chunjiang Liu; Yuanyuan Chen; Fengqing Jiang; Yue Huang; Hang Hua; Zhengqing Yuan; Kaiyuan Zheng; Luyao Niu; Bhaskar Ramasubramanian; Basel Alomair; Xiangliang Zhang; Misha Sra; Zichen Chen; Radha Poovendran; Zhangchen Xu. (2026). *Visual Aesthetic Benchmark: Can Frontier Models Judge Beauty?*. [arXiv:2605.12684v1](https://arxiv.org/html/2605.12684v1).

Péter Ferenc Gyarmati; Dominik Moritz; Torsten Möller; Laura Koesten. (2026). *Structured Visualization Design Knowledge for Grounding Generative Reasoning and Situated Feedback*. [arXiv:2512.20306v3](https://arxiv.org/abs/2512.20306v3).

Kiyohito Iigaya; Sanghyun Yi; Iman A. Wahle; Koranis Tanwisuth; John P. O’Doherty. (2021). *Aesthetic preference for art can be predicted from a mixture of low- and high-level visual features*. Nature Human Behaviour. [doi:10.1038/s41562-021-01124-6](https://doi.org/10.1038/s41562-021-01124-6).

Helmut Leder; Benno Belke; Andries Oeberst; Dorothee Augustin. (2004). *A model of aesthetic appreciation and aesthetic judgments*. British Journal of Psychology. [doi:10.1348/0007126042369811](https://doi.org/10.1348/0007126042369811).

Kun Li; Lai-Man Po; Hongzheng Yang; Xuyuan Xu; Kangcheng Liu; Yuzhi Zhao. (2025). *AesBiasBench: Evaluating Bias and Alignment in Multimodal Language Models for Personalized Image Aesthetic Assessment*. [arXiv:2509.11620v1](https://arxiv.org/html/2509.11620v1).

Paul J. Locher. (2014). *Empirical investigation of the elements of composition in paintings: a painting as stimulus*. The Cambridge Handbook of the Psychology of Aesthetics and the Arts. [doi:10.1017/CBO9781139207058.013](https://doi.org/10.1017/CBO9781139207058.013).

Xiangyu Ma; Mengmi Zhang; Shannon Ang; Minne Chen. (2026). *Tastes without distinction: silicon samples and the synthetic construction of tastes*. [arXiv:2606.30085v2](https://arxiv.org/html/2606.30085v2).

Mantas Mazeika; Xuwang Yin; Rishub Tamirisa; Jaehyuk Lim; Bruce W. Lee; Richard Ren; Long Phan; Norman Mu; Adam Khoja; Oliver Zhang; Dan Hendrycks. (2025). *Utility Engineering: Analyzing and Controlling Emergent Value Systems in AIs*. [arXiv:2502.08640v2](https://arxiv.org/html/2502.08640v2).

Yi-Hao Peng; Jeffrey P. Bigham; Jason Wu. (2025). *DesignPref: Capturing Personal Preferences in Visual Design Generation*. [arXiv:2511.20513v1](https://arxiv.org/abs/2511.20513v1).

Pouya Pezeshkpour; Estevam Hruschka. (2024). *Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions*. [ACL Anthology: 2024.findings-naacl.130](https://aclanthology.org/2024.findings-naacl.130/).

Nina Rimsky; Nick Gabrieli; Julian Schulz; Meg Tong; Evan Hubinger; Alexander Turner. (2024). *Steering Llama 2 via Contrastive Activation Addition*. [ACL Anthology: 2024.acl-long.828](https://aclanthology.org/2024.acl-long.828/).

Nishant Subramani; Nivedita Suresh; Matthew Peters. (2022). *Extracting Latent Steering Vectors from Pretrained Language Models*. [ACL Anthology: 2022.findings-acl.48](https://aclanthology.org/2022.findings-acl.48/).

Alina Sudakov; Guy Bar-Shalom; Fabrizio Frasca; Haggai Maron. (2026). *Learning Cross-Model Activation Alignments with Explicit Many-to-Many Layer Maps*. [arXiv:2610.09058v1](https://arxiv.org/abs/2610.09058v1).

Alexander Matt Turner; Lisa Thiergart; Gavin Leech; David Udell; Juan J. Vazquez; Ulisse Mini; Monte MacDiarmid. (2024). *Steering Language Models With Activation Engineering*. [arXiv:2308.10248v5](https://arxiv.org/abs/2308.10248v5).

Jason Wu; Amanda Swearngin; Arun Krishna Vajjala; Alan Leung; Jeffrey Nichols; Titus Barik. (2026). *Improving User Interface Generation Models from Designer Feedback*. [arXiv:2509.16779v2](https://arxiv.org/abs/2509.16779v2).

Yuguang Zhao; Jeroen Stumpel; Huib de Ridder; Maarten W. A. Wijntjes. (2023). *Zooming in on style: Exploring style perception using details of paintings*. Journal of Vision. [doi:10.1167/jov.23.6.2](https://doi.org/10.1167/jov.23.6.2).

**Software method source.** Luxia. (2026). *metabasis: steering-vector transport between language models*. Primary project README, inspected snapshot 2026-12-02. [Pinned README](https://raw.githubusercontent.com/LuxiaSL/metabasis/9ea87e57c30237f8864644259d6b9214d9c5a5c4/README.md).
