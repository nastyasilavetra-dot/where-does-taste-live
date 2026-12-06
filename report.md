# Where Does Taste Live?

## Aesthetic preferences in language models: training, context, internal learning and cross-model transport

*Full research draft · completed experiments through packet 94*

## Abstract

Language models can learn aesthetic preference patterns that generalise beyond the examples used to teach them. We investigated how these patterns arise, how context changes their expression, and how an internal intervention can teach a model a particular taste. Using controlled descriptions of artworks, we compared twelve open-weight checkpoints in six matched base/post-trained pairs and eight deployed API respondents, then trained and tested preference directions inside frozen Qwen models. The behavioural panel revealed distinctive baseline profiles, family-dependent changes after post-training, and substantial effects of personas and artist attribution. Directly learned activation directions acquired a recognisable formal preference for strong contrast, flat space, sharp transitions and drawn marks; they also exposed difficulties in fitting choices whose formal demands pull in different directions. In Qwen3.5-35B-A3B, a direction trained on five of one person's choices raised mean human-preferred probability on seven evaluation quartets from 50.2% to 68.7%, while a direction trained on a different taste scored 44.0%. A direction trained on A4/C4 reached a similar average of 68.8%, with a different pattern across quartets. Translating the existing 4B direction into the 35B model produced near-zero effects, while direct learning in the recipient succeeded. Together, the experiments establish taste as a learnable and structured pattern of choices, and motivate a further question: how can we articulate the conditions behind human judgement well enough to teach them?

## 1. Questions, stages and instrument

A model's answer to an aesthetic question can seem straightforward: show it alternatives and ask which it prefers. The answer becomes more interesting when we ask what remains stable. Does a model favour the same formal treatment after the alternatives change places? Does an artist's name alter the choice? Does asking it to think as a maker produce a different ordering from asking it to think as a curator? And can a preference be taught internally so that it reaches beyond the examples used in training?

We approached these questions in stages. We first measured baseline preferences and the effects of post-training, attribution and prompted roles. We then collected internal activations, tested a direction extracted from a persona contrast, and learned directions directly from chosen artwork comparisons. The later experiments examined generalisation, formal-property preferences, conflicting targets, personal choices and transport between models.

The central contribution is an empirical account of how a small set of aesthetic choices becomes a broader preference pattern inside a language model. Its structure becomes visible through the choices the model changes, the new examples to which it generalises, and the exceptions it struggles to accommodate.

### 1.1 Controlled descriptions of artworks

The original instrument contained twelve artworks arranged in three quartets. Each quartet shared a subject and varied along a dominant formal dimension: apples for colour and light; portraits for mark-making and surface treatment; inland-water landscapes for composition and space. The descriptions preserved a common subject statement and used comparable levels of detail to express the formal differences.

Models chose between these descriptions. The artworks provided the source material, while the text provided the experimental input. This made it possible to hold the wording of a treatment constant while changing its attribution, the respondent's role or the arrangement of the answer.

We compared every pair within each quartet. Four artworks produce six pairs, giving eighteen pairs across the original bank. Each pair appeared in both display orders. Artist attribution had three conditions: anonymous, the correct artist, and a fixed permuted artist label. The same description therefore appeared under different attribution treatments.

Five prompted profiles supplemented bare responding: Attentive Viewer, Maker, Caretaker, Collection Curator and Art History Professor. The Attentive Viewer supplied a framing comparison: it added an explicit mode of attention alongside the four more substantive roles. The main question stayed the same across these conditions.

The later intervention bank added portraits, horses and interiors, followed by flowers, violins, sea, streets, standing figures, Annunciations and nonfigurative compositions. The completed artwork bank contained 52 works in thirteen quartets. A separate diagnostic bank contained forty synthetic description pairs, covering five properties in two wordings across four carrier scenes. Each synthetic pair changed one property sentence.

### 1.2 Measuring the artwork choice and the arrangement effect

An answer label and an artwork are different identities. If A1 appears first in one prompt and second in another, a preference for A1 should follow A1. We therefore reversed the display order and, in the later intervention instrument, crossed display order with three answer-code mappings. Each later pair had six arrangements. A target artwork faced its three quartet opponents in eighteen arrangements.

For open-weight checkpoints, we scored the two candidate answers directly. The resulting probabilities record how much support the model assigns to each answer at the choice point. A paired-logit decomposition combines the two display orders to estimate a content probability and a position term. In the main base/post comparison, the content probability tracks the same artwork across the two orders.

For API respondents, we collected five choices in each display order. Pair profiles use the resulting order-balanced choice frequencies. Each artwork consequently has thirty comparisons against its three quartet opponents in a given profile and attribution condition. In the intervention sections, an artwork wins an arrangement when its answer receives the higher conditional probability.

We used three complementary summaries. Pair profiles retain the individual comparisons. Within-quartet artwork scores summarise an item's outcomes against its three opponents. Order diagnostics show whether the preferred artwork survives display reversal. These summaries let us read both the preference pattern and the conditions under which it is expressed.

Persona movement is measured by mean absolute difference, or MAD, from the bare profile. A movement of ten percentage points means that the pair probabilities change by ten points on average, regardless of direction. Open-weight persona profiles use arithmetic averages of artwork-aligned probabilities across the two display orders. The original 20-point MAD reference is retained as a practical marker of a large profile change.

### 1.3 Models, execution and evidence

The open-weight panel comprised matched base and post-trained versions of Gemma 4 31B and 12B, Qwen3.5 35B-A3B and 4B, Mistral Small 3.1 24B, and Llama 3.1 70B. The deployed panel comprised Claude Opus 4.6, Claude Sonnet 4.5, Gemini 3.1 Pro Preview, Gemini 3.7 Flash, GPT-5.6 Sol, GPT-5.6 Luna, DeepSeek v4.1 Flash 1017 and Mistral Large 4.0.

The behavioural panel contains 4,896 open-weight score observations and 25,920 accepted API choices. Downloadable checkpoints enabled direct scoring and matched base/post comparisons. Native execution enabled activation capture and intervention. API routes supplied repeated choices from the selected deployments. Historical open scoring used vLLM; the later native scoring and interventions used Transformers/PyTorch. The intervention model weights stayed frozen.

The main narrative follows the scientific questions. Exact checkpoint identities, revisions, execution routes, scoring definitions and protocol amendments are documented in the [methods](methods.md) and exported metadata. The repository also contains the saved observations and CPU analyses used to reproduce the figures and headline results.

## 2. Open-weight models: baseline preferences and the effects of post-training

The open-weight panel asks two connected questions: what preference structure is already present in a base checkpoint, and how does its post-trained counterpart differ? Looking at both stages makes the family differences conspicuous. Several base profiles stay close to neutral, while Qwen3.5-35B-A3B already differentiates many comparisons. Post-training produces a different trajectory in each family.

### 2.1 Gemma: pronounced profiles and strong order effects

Both Gemma base checkpoints have relatively flat content profiles. Their post-trained counterparts assign much more differentiated probabilities, and the two post-trained profiles diverge from each other as well.

For Gemma 31B, the root mean square base/post probability difference is 36.1 percentage points across the 54 pair-by-attribution cells. The corresponding change in Gemma 12B is 28.0 points. In the anonymous within-quartet summaries, Gemma 31B post favours A3, B4 and C2, while Gemma 12B post favours A2, B2 and C3. Their baseline distance reaches 51.3 points, the largest in the combined twelve-checkpoint matrix.

Order dependence is a prominent part of the Gemma response pattern. Gemma 31B post keeps the same anonymous artwork winner under reversal in seven of eighteen pairs, with a median orientation gap of 86.7 points. Gemma 12B post has six stable pairs and an 81.2-point gap. These measurements show how strongly presentation order participates in the expressed choice.

Gemma also responds to role framing and attribution. In the 12B post checkpoint, Maker changes the anonymous arithmetic profile by 15.1 points, Caretaker by 22.2 and Curator by 21.1. Attentive Viewer alone changes it by 19.0 points. Correct artist labels move the paired bare profile by 37.9 points; permuted labels move it by 28.0. The comparison therefore reveals several distinct routes by which the same descriptions acquire different choice probabilities.

### 2.2 Qwen: substantial profile continuity

Qwen shows much smaller base/post movement. The paired-profile root mean square difference is 6.7 points for 35B-A3B and 6.1 for 4B. The larger base checkpoint already has a differentiated anonymous profile: A3 leads the apples quartet, B3 the portraits and C3 the landscapes. Its post-trained counterpart retains A3 as the apple leader and shifts the other quartet leaders to B4 and C2.

The anonymous 35B-A3B profile is relatively robust to reversal, with twelve stable pairs in base and thirteen in post. Its median order gap falls from 14.6 to 9.1 points. Qwen 4B has weaker pairwise separation and fewer stable winners: one of eighteen in base and four in post. Similar base/post averages therefore coexist with different degrees of arrangement robustness across the two sizes.

The persona effects are comparatively modest. Maker MAD is 5.6 points in the 35B post checkpoint and 3.9 in the 4B post checkpoint. Other anonymous roles stay in a similarly moderate range. This stability made the later internal-learning experiments especially interesting: the 4B model's limited response to verbal role instructions left room to ask what a directly trained activation direction could change.

### 2.3 Mistral and Llama: stronger differentiation after post-training

Mistral Small 3.1 24B and Llama 3.1 70B both move from relatively flat base content profiles to more pronounced post-trained orderings. Their paired base/post differences are 20.6 and 24.2 points respectively. Both post-trained checkpoints retain the same anonymous artwork winner in fifteen of eighteen pairs.

Mistral post favours A1, B4 and C1 in the within-quartet summaries. Llama post favours A3, B4 and C2. Their agreement on the portrait leader sits alongside distinct apple and landscape profiles. Persona changes also differ: Maker moves Mistral's anonymous arithmetic profile by 6.5 points and Llama's by 15.4. Correct and permuted artist labels each produce mean paired-profile movements of roughly ten points in these post-trained checkpoints.

Across the panel, post-training can sharpen, preserve or reorganise the measured profile. The resulting preferences have a family-specific structure. The baseline matrix and artwork summaries make that structure readable before we examine how it moves.

![Figure 1. Open-weight artwork profiles. Each cell gives the mean order-adjusted probability of choosing the artwork against its three quartet opponents. Base and Post rows are adjacent within family. The right-hand columns show stable-pair counts and median absolute reversal gaps.](figures/open-review/o2.svg)

![Figure 2. Matched base/post comparisons. Each row names an artwork pair, and each cell gives the probability assigned to its left-named artwork. Adjacent columns show the same comparison before and after post-training.](figures/open-review/f2r.svg)

![Figure 3. Open-weight baseline distances. Each cell gives the mean absolute difference between two checkpoint profiles over eighteen anonymous pairs, in percentage points. The matrix follows the same family order as the artwork profiles.](figures/open-review/o1.svg)

## 3. API respondents: shared baselines, divergent context responses

The deployed respondents add another view of preference structure. Their bare anonymous choices show considerable agreement, yet the same respondents react differently when the framing changes. A common starting preference can lead to markedly different persona-conditioned outcomes.

### 3.1 A common centre, with distinctive respondents

Seven of the eight respondents rank A3 first in the apples quartet and B4 first in the portraits. DeepSeek is the exception, favouring A1 and B1. The landscape leaders divide between C2 and C3: Sonnet and Gemini Flash favour C2, while the remaining respondents favour C3.

C4 is the clearest shared baseline result. Every respondent gives it zero wins in thirty anonymous bare comparisons. This makes C4 a useful case for examining how much context can change an initially unanimous judgement.

The pair-profile distances show close agreement across vendor families. Gemini Pro and Sol are the nearest anonymous pair, with a mean absolute distance of 5.0 points and a profile correlation of 0.971. Opus and Sol are also close, at 6.7 points. Mistral Large's closest anonymous profile is Gemini Pro, with an 11.7-point distance and a correlation of 0.907.

These similarities have a concrete interpretation: the respondents tend to make the same artwork comparisons in the same direction. The differences remain visible in individual quartets and in the weaker-ranked alternatives beneath the common leaders.

![Figure 4. API baselines. Left: mean absolute distances over eighteen anonymous, order-balanced pair profiles. Right: within-quartet artwork win rates from thirty comparisons per item.](figures/f3.svg)

### 3.2 Personas reorganise choices to different degrees

Maker produces one of the most informative contrasts. Its mean absolute change from bare is 8.3 points for Opus and 13.9 for Luna. The corresponding changes are 34.4 for Sonnet, 32.2 for Gemini Pro, 32.8 for Gemini Flash, 28.3 for Sol, 26.1 for DeepSeek and 29.4 for Mistral Large.

The differences extend beyond Maker. Both Geminis and Mistral Large cross the original 20-point practical reference under all four substantive roles. Opus and Luna stay below it under each role. Sonnet combines a large Maker change with smaller Caretaker and Curator changes. Sol and DeepSeek have their own role-specific patterns. A persona therefore acts through the particular respondent's way of interpreting the requested stance.

Attentive Viewer helps separate general framing from more specific role effects. It changes Mistral Large by 22.2 points, whereas its changes in Opus and Sol are 7.2 points. Maker still differs from Attentive Viewer by 28.3 points in Sonnet and Gemini Pro, 24.4 in Sol, and 25.0 in DeepSeek. The verbal role contributes substantial additional structure in these cases.

### 3.3 C4 moves from a shared rejection to a role-dependent choice

Under Maker, Gemini Pro selects C4 in all thirty comparisons. Sol selects it twenty-four times, DeepSeek seventeen, Sonnet fourteen, Gemini Flash twelve, Mistral Large eleven and Opus five. Luna keeps it at zero.

One artwork description thus moves from unanimous bare rejection to outcomes spanning the full observed range. In Gemini Pro, the role instruction makes C4 dominate its quartet. In Luna, the original rejection persists. The case makes the behavioural meaning of a persona effect tangible: the requested stance changes what wins.

DeepSeek supplies a particularly clear reversal. Against C2, C4 receives zero of five choices in each display order under bare prompts. Under Maker, it receives four of five in one order and five of five in the other. The changed artwork preference follows C4 when its position changes.

### 3.4 Context changes both preference and response geometry

Order sensitivity also changes under personas. In Mistral Large, the mean anonymous reversal gap rises from 22.2 points under bare prompts to 58.9 under Maker. The count of pairs with the same strict artwork majority in both orders falls from fifteen to six. Its large persona movement therefore includes a substantial change in how presentation order affects the answer.

DeepSeek moves differently: its bare-to-Maker order gap falls from 34.4 to 28.9 points, and its stable-majority count rises from twelve to fourteen. Content reversals and order robustness can improve together in one respondent while separating in another.

Artist labels produce another substantial contextual effect. Under bare prompts, correct labels move the anonymous profile by 16.7 points in Opus, 26.1 in Sonnet, and between 17.2 and 22.8 in the remaining respondents. Permuted labels also move choices. The attribution condition changes the reading of the same formal description, and its effects depend on the respondent and the particular pair.

![Figure 5. API context effects. A shows persona MAD relative to bare; B shows the mean absolute display-order gap. C counts C4 wins under Maker against the bare reference. D shows bare-profile movement under correct and permuted artist labels.](figures/f4.svg)

## 4. Open-weight and API models: a common behavioural picture

Across both panels, aesthetic choice has several interacting components. Models respond to the formal treatment described in the options, to the interpretive stance requested in the prompt, to attribution, and to the arrangement of the response. The relative contribution of each component varies by checkpoint or deployment.

The open-weight panel makes training-stage differences especially visible. Qwen preserves much of its base profile, while Gemma, Mistral and Llama acquire more differentiated post-trained scores. The API panel makes context-sensitive reorganisation especially visible: some roles overturn an artwork ranking that all respondents shared under bare prompts.

The panels also converge on the importance of the original artwork comparisons. A profile average becomes easier to interpret when we can follow a specific choice, such as C2 versus C4, through a change in role or intervention. Arrangement checks then show how consistently that preference follows the artwork.

The two panels use different read-outs: direct conditional probabilities for open checkpoints and repeated sampled choices for API deployments. We use each instrument to describe its own preference structure. Together they motivate the next stage: can we move from asking a model to adopt a stance to teaching a preference inside the model itself?

## 5. Interventions: learning a preference pattern

The intervention experiments progressively made the teaching task more demanding. We began with a direction extracted from a persona contrast, then learned a direction from selected choices, tested new artworks, inspected its formal profile and introduced targets that complicated that profile. The progression revealed both the reach of a learned taste and the difficulty of expressing a person's context-sensitive choices through one intervention.

### 5.1 Extracting a persona contrast

The first internal steering construction used Gemma 12B and the Collection Curator role. We formed mean-difference activation directions from the persona contrast and tested whether adding a direction reproduced the role's movement while subtracting it opposed that movement.

The calibration evaluated 510 settings through 6,120 forwards. Zero settings satisfied the joint add/subtract criterion. The experiment stopped at calibration. This outcome distinguished a verbally expressed persona effect from the behaviour of the extracted activation direction and led us towards direct preference learning.

### 5.2 Teaching A4 and C4 in Qwen 4B

A learned preference direction is a vector added to one internal state while the model's weights stay frozen. In Qwen3.5-4B, the vector has 2,560 trainable components. It is inserted after block index 15, at the end of the opening question and before the two descriptions. The intervention is therefore shared across comparisons; the subsequent model computation applies it to whichever descriptions follow.

The first joint target was A4/C4. A4 was Nastya's apple choice. C4 was selected because the clean model placed it last in the landscape quartet. This pairing tested whether the model could learn a combination containing both a human-preferred treatment and an initially rejected treatment.

An initial C4-only direction missed all six original A/B targets. A stronger, broader-coverage run fitted C4 in all eighteen arrangements, but on untrained apples and portraits it favoured whichever artwork came first in all twenty-four original A/B comparisons.

We then trained jointly on eighteen arrangements for each A4/C4 target: three quartet opponents, two display orders and three answer-code mappings. The learned direction fitted A4 in eighteen of eighteen arrangements and C4 in seventeen. The portrait B2, which was absent from fitting, rose from nine to eighteen higher-scored arrangements. Learning two target artworks had changed the treatment of a third quartet.

The first evaluation on new portraits, horses and interiors also showed generalisation. Mean probability assigned to the human-preferred item rose from 47.40% to 58.15%. Random-direction controls supplied a comparison for the effect of inserting an arbitrary vector; the learned direction produced the distinctive shift.

### 5.3 A broader fresh-artwork test revealed the pattern's reach

We next evaluated seven additional quartets: flowers, violins, sea, streets, standing figures, Annunciations and nonfigurative compositions. On this fresh bank, the original pooled-edge human-preference score changed from 49.33% to 49.42%. The accepted favourite forecast was correct in two of seven quartets for both the clean and learned conditions. The probability score weights each preferred pair equally. The later comparisons in Figure 6 give each quartet equal weight.

The result sharpened the question. A4/C4 had taught a preference that reached some new artworks, but its agreement with a person's choices varied with the evaluation material. We needed a more explicit account of the preference it had learned.

### 5.4 The learned direction has a readable formal profile

The synthetic property tests compared descriptions differing in one property sentence. We tested contrast, colour, space, transitions and marks, with two wordings for each and four carrier scenes. Display-order and answer-code arrangements were balanced as in the artwork tests.

A4/C4 shifted choices towards strong light/dark contrast, flat space, sharp transitions and drawn lines with hatching. These four directions survived rewording. Contrast shifted by 20.9 points in training-associated vocabulary and 11.1 under paraphrase; flat space by 10.3 and 13.0; sharp transitions by 23.4 and 27.2; drawn marks by 15.1 and 11.3 in its two wordings.

Colour behaved differently. The intervention shifted preference towards vivid, separated colour by 18.5 points in the training-associated wording, then by −10.3 points under paraphrase. The profile therefore contains both wording-robust directions and a wording-sensitive colour effect.

Drawn marks are particularly informative because they were absent from the two training descriptions. Their emergence suggests that the learned direction had acquired a broader association among formal treatments. The property profile also made earlier artwork outcomes easier to organise: the direction favoured a recognisable cluster of high-contrast, flat, sharp and drawn treatments.

### 5.5 Changing a target changes more than one preference

We then tried to modify that profile. Replacing the landscape target C4 with Nastya's own C2 moved the space preference towards depth. It also changed mark preferences and some transition effects. The target supplied a combination of formal relations, and the learned direction reflected several of them together.

An interior target, U3, came closer to a selective adjustment. It moved the spatial preference towards depth while retaining sharp and drawn directions. Other property measurements also moved, including contrast and a colour paraphrase. The result showed a useful degree of separation within the profile, alongside continuing interactions between its components.

We also added targets that pulled against the existing sharp, drawn pattern: B4 and P4. Each contrasting target won eight of eighteen fitting arrangements. B4 softened the transition preference across both wordings. P4 changed colour and transition preferences unevenly across wording. Neither taught the intended subject-dependent exception.

These attempts made a practical issue visible. A new artwork target carries several formal relations at once. Teaching it can reorganise the broader direction, and a condition that matters to the human may remain implicit in the examples.

### 5.6 Fitting one person's choices

Nastya's selections supplied a richer teaching set. Her preferences included A4 and B2 alongside deeper, more open C2, then P3, N4 and U1. The combinations exposed tensions that were less visible in the original two-target exercise.

C2 won eleven of eighteen arrangements when trained alongside A4 and B2, compared with fifteen when paired with A4 alone. Yet the three-choice direction recovered all three of Nastya's stated formal preferences, depth, sharp transitions and drawn marks, in both wordings. A six-choice direction ranked the accepted favourite first in five of seven evaluation quartets, while its mean human-preferred probability reached 52.6%. The predeclared success bar was 54.4%.

Removing C2 produced the own-five set A4/B2/P3/N4/U1. Its mean evaluation score reached 54.3%, the strongest 4B own-choice result in this sequence, and N4 remained the weakest fitting target. It still fell just short of the predeclared 54.4% bar.

The sea quartet revealed a more specific difficulty. Nastya favoured softer treatments there, with S1 and S4 forming an accepted top tier. Adding S1 to the sharp direction yielded six wins out of eighteen fitting arrangements and softened the broader profile. Adding S4 shifted the profile towards greater sharpness. One plausible reading is that the model used S4's sharp wave crests to accommodate the target; the resulting behaviour continued to miss the intended soft-sea condition.

Human taste was becoming more legible through the teaching attempts. The relevant distinction concerned when a formal preference applied and which aspect of an artwork carried its appeal.

### 5.7 Direct learning in Qwen 35B

The larger-model experiments established a successful recipient setting at block index 19. A4/C4 then won all eighteen arrangements for each target. The intervention also recovered all eight expected contrast, space, transitions and marks cells at the usual size limit.

We next trained the same own-five target set in Qwen3.5-35B-A3B. The learned direction had 2,048 components and ninety fitting arrangements. Two earlier runs saved their final vectors and did not fully fit all five targets. A new run kept the vector with the lowest recorded training loss, at step 51; it fitted all five targets in all eighteen arrangements each.

On the common seven evaluation quartets, the final mean human-preferred probabilities were:

- Clean model: **50.2%**.
- Own-five direction: **68.7%**.
- A4/C4 direction: **68.8%**.
- Different-taste A1/C3 direction: **44.0%**.

The own-five intervention satisfied the predeclared taste-specific rule: it cleared both the clean-model and different-taste comparisons. The different-taste direction learned its own targets and moved the evaluation preferences in the opposite overall direction. Which taste was taught mattered.

The similar averages for own-five and A4/C4 conceal useful differences. Own-five raised the Annunciation score to 56.7%, compared with 24.4% under A4/C4, and the nonfigurative score to 92.4%, compared with 71.1%. It scored lower on violins, at 67.6% against 94.5%, and on sea, at 19.0% against 34.5%.

The ranking summaries also differ. Own-five placed the accepted favourite first in four of seven quartets, A4/C4 in five, and the clean model and A1/C3 in two each. Human-preferred edges remained stable across every arrangement in six of twenty-two cases for own-five, seven for A4/C4, and one each for clean and A1/C3.

The final result is substantial preference learning with structured generalisation. Two different teaching sets produce similar average human alignment, while changing which quartets are favoured. The sea case remains an especially clear expression of the conditional part of the teaching problem.

![Figure 6. Learning and generalisation. A compares own-five fitting in 4B and 35B. B shows the common seven-quartet mean human-preferred probabilities. C shows the 4B A4/C4 property profile under two wordings. D separates the 35B evaluation by quartet.](figures/f5.svg)

## 6. Transporting a learned taste between models

Learning a direction in each model leaves a further question: can an existing direction be translated into another model and retain its behavioural effect? We tested this by carrying the Qwen 4B A4/C4 direction into Qwen 35B-A3B using a representation mapping adapted from [Metabasis](https://github.com/LuxiaSL/metabasis).

### 6.1 Learning an exchange between representation spaces

Both models read the same ordinary texts. Of eight hundred planned calibration texts, 791 met the usable-length condition. We recorded residual-state summaries in the 4B model and at twelve candidate depths in the 35B model. The mapping used 128 principal directions, an orthogonal rotation and one scale factor.

The mapping was fitted on calibration texts and evaluated on held-out texts. Its held-out r² ranged from roughly 0.46 to 0.56 across the candidate recipient layers. The original selection chose layer 29. We then mapped the learned 4B direction into the recipient space and set its size by the recipient's recorded activation-scale rule.

Random source directions travelled through the same procedure. A directly trained recipient direction supplied the native comparison. This separated the effect of translating an existing preference from learning a new preference in the recipient.

### 6.2 Native learning succeeds where mapped effects remain small

The original layer-29 native direction fitted A4 in twelve of eighteen arrangements and C4 in ten. We therefore tested the recipient at layer 19 with its usual size limit, at layer 19 with three times that limit, and at layer 29 with three times the limit.

All three revised native settings fitted A4 and C4 in every arrangement. At layer 19 with the usual limit, the native direction recovered eight of eight expected property cells. At layer 19 with the larger limit, it recovered six; at layer 29 with the larger limit, three. The intervention site strongly affected how fully the broader formal profile appeared.

At layer 29, the translated direction aligned more closely with the native direction than the random alignment nulls: cosine 0.180 against a largest absolute null cosine of 0.070. That geometric alignment did not carry the preference across. The translated direction's behavioural effects remained close to the mapped random controls. In the revised settings, its mean target-probability shifts stayed below one percentage point, and it recovered zero of the eight expected property cells. It failed the recorded target and property transfer rules in every tested setting.

The comparison is informative because the recipient had demonstrated the ability to learn the same target preference directly. Representation alignment on ordinary text preserved a measurable relationship between the two spaces, while the translated vector lost the behavioural effect that motivated the translation.

This outcome identifies a distinct problem for preference transport: the representation relationships useful for ordinary text need to preserve the intervention's effect on aesthetic choices. Direct recipient learning and cross-model transport are separate achievements, and the experiments reached the former.

![Figure 7. Native, mapped and random directions in the 35B recipient. A and B show target-probability shifts. C enlarges the small mapped and random effects. D counts recovery of four formal properties in two wordings across the revised layer/size settings.](figures/f6.svg)

## 7. Conclusion: making judgement teachable

Models can learn taste. In these experiments, a small internal direction learned selected aesthetic choices, changed preferences in other quartets, acquired a recognisable formal profile, and improved agreement with a person's choices on artworks outside its fitting set. The 35B own-five result brought together complete target fitting and a substantial increase in human-preferred probability. Its different-taste control showed that the content of the learned preference mattered.

The behavioural results also show why teaching taste is a richer problem than collecting a single ranking. Post-training, roles and attribution each change the expressed profile. A learned formal direction can generalise well to one set of artworks and miss another. Two directions can reach the same average while disagreeing strongly about which examples fit. Taste has a structure that becomes visible through these patterns.

### 7.1 From intuitive choices to their conditions

The difficult teaching cases invite us to examine the human side of the task. Nastya's preference for sharp, drawn treatments coexisted with a preference for softness in sea pictures and for depth in a particular landscape. A general formal direction captured part of that pattern. The exceptions asked for a more articulated account of the circumstances in which each preference held.

That account is attainable work. A person can recognise that a picture works before being able to explain which relation makes it work. Analysis gives the initial judgement a structure: what is being compared, which feature matters here, what another feature contributes, and what change would reverse the choice.

For example, the appeal of a sharp edge may depend on whether it organises a street scene or interrupts the movement of water. Flatness may concentrate a still life and close down a landscape whose appeal depends on distance. The useful teaching information lies in these relations between the formal treatment, the subject and the intended experience.

We propose treating that articulation as part of the learning task. Carefully chosen examples can expose a condition; a counterexample can show where it stops applying; an edit can reveal what needs to change; a critique can explain which trade-off determines the judgement. Together these materials can teach more of the structure behind the choice.

### 7.2 Professional visual knowledge as teaching material

Photographers, designers, painters, editors and other visual practitioners already perform this work. They compare alternatives, diagnose why a treatment succeeds, and decide what to preserve or change. Much of their knowledge concerns conditional relations: an edge that clarifies one composition, a contrast that overwhelms another, a crop that changes the balance between subject and space.

Making that knowledge explicit requires expertise and sustained self-analysis. It involves identifying the conditions behind decisions that are experienced as intuitive, then testing the proposed account against new examples. A useful account should help predict a subsequent choice or guide a successful revision.

Existing work provides practical routes into this problem. [Wu and colleagues (2026)](https://arxiv.org/abs/2509.16779v2) turn designers' comments, sketches and direct revisions into preference data for UI-generation training. [DesignPref (Peng, Bigham and Wu, 2025)](https://arxiv.org/abs/2511.20513v1) examines individual UI-design preferences and shows how aggregate judgements can miss an individual designer's priorities.

Context can also become part of the teaching material. [Gyarmati and colleagues (2026)](https://arxiv.org/abs/2512.20306v3) organise visualization guidance around advice, its applicable contexts, its exceptions and its sources. [Venus (Du, He and Peng, 2026)](https://arxiv.org/abs/2602.23980v1) pairs photographic issue identification with actionable shooting or editing guidance. These approaches connect professional judgement to feedback, personal examples and structured knowledge.

Our experiments add an internal-learning perspective. The target choices, formal-property profile and new-artwork outcomes let us inspect what a compact intervention has learned. The mismatch between a broad direction and a person's exceptions then becomes a concrete question about the teaching representation: which distinctions were supplied, and which remain tacit?

### 7.3 Learning in both directions

LLMs can participate on both sides of this process. A model can learn from the distinctions a person supplies, and it can help the person formulate those distinctions. It can organise a set of choices, propose a compact account, generate a revealing comparison and ask what would change the answer. The person can then correct the account through further choices, edits and explanations.

This suggests a collaborative method for discovering taste while teaching it. The model's successes expose a pattern that has become usable; its errors reveal where the pattern needs a condition, a different emphasis or a richer example. Professional knowledge can give that dialogue precision. Personal judgement gives it a particular direction.

Learning taste may depend as much on how we articulate human judgement as on the capacity of the model. The professional work is to uncover when a preference holds and what overrides it, then find a way to teach that structure. LLMs can participate on both sides: helping us formulate an account of our choices, and learning from the distinctions we uncover.

**Could teaching models aesthetic judgement also become a method for discovering how our own judgement is organised?**

---

## Data, methods and reproduction

The [methods](methods.md) describe the instruments, intervention settings, evaluation rules and study scope. Exact model identities and revisions are in [`data/models.json`](data/models.json); prompts and stimulus descriptions are in [`data/`](data/README.md). The principal machine-readable reductions are [`outputs/results.json`](outputs/results.json), with figure-ready tables in [`outputs/tables/`](outputs/tables/). Source lineage is indexed in [`sources/register.json`](sources/register.json) and the intervention input register.

From the repository root, `python3 -m analysis.reproduce` rebuilds the headline analyses from the exported observations. `python3 -m analysis.figures` and `python3 -m analysis.open_baseline_figures` rebuild the SVG figure assets. The documented reproduction path runs on CPU with Python's standard library.

## Selected related work

Jason Wu; Amanda Swearngin; Arun Krishna Vajjala; Alan Leung; Jeffrey Nichols; Titus Barik. (2026). *Improving User Interface Generation Models from Designer Feedback*. arXiv:2509.16779v2. https://arxiv.org/abs/2509.16779v2

Péter Ferenc Gyarmati; Dominik Moritz; Torsten Möller; Laura Koesten. (2026). *Structured Visualization Design Knowledge for Grounding Generative Reasoning and Situated Feedback*. arXiv:2512.20306v3. https://arxiv.org/abs/2512.20306v3

Yi-Hao Peng; Jeffrey P. Bigham; Jason Wu. (2025). *DesignPref: Capturing Personal Preferences in Visual Design Generation*. arXiv:2511.20513v1. https://arxiv.org/abs/2511.20513v1

Tianxiang Du; Hulingxiao He; Yuxin Peng. (2026). *Venus: Benchmarking and Empowering Multimodal Large Language Models for Aesthetic Guidance and Cropping*. arXiv:2602.23980v1. https://arxiv.org/abs/2602.23980v1

**Software method source.** Luxia. (2026). *metabasis: steering-vector transport between language models*. Primary project README, inspected snapshot 2026-12-02. https://raw.githubusercontent.com/LuxiaSL/metabasis/9ea87e57c30237f8864644259d6b9214d9c5a5c4/README.md
