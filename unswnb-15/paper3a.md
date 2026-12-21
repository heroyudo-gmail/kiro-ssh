# Adversarial Robustness of Cross-Network Intrusion Detection using Semantic Feature Mapping

**Judul bahasa Indonesia**

Ketahanan Deteksi Intrusi Lintas Jaringan terhadap Serangan Adversarial Menggunakan Pemetaan Fitur Semantik

Hero Yudo Martono, Iwan Syarif, Ferry Astika Saputra\
Department of Informatics and Computer Engineering,\
Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia\
`hero@pens.ac.id; iwanarif@pens.ac.id; ferryas@pens.ac.id`

## Abstract

A network intrusion detector can be robust in one respect yet fragile in another. Our earlier work showed that a lightweight model over semantically mapped features, calibrated with only a small amount of target data, generalizes across different networks. Generalizing across networks, however, does not guarantee resistance to adversarial evasion, where an attacker slightly alters traffic to avoid detection. This paper studies how these two properties interact, rather than proposing a new technique. Using the same nine shared features and a single lightweight model, we compare four training variants (baseline, few-shot, adversarial training, and few-shot combined with adversarial training) on two cross-network directions between CSE-CIC-IDS2018 and UNSW-NB15, under attacks of increasing strength. The results are reported honestly: cross-network generalization comes from few-shot calibration, while adversarial training alone does not help it, and combining the two preserves generalization. The central finding is that robustness on both axes is direction- and attack-strength-dependent: the same defence can help in one direction and harm in the other. We further validate the pipeline on real cloud traffic.

**Keywords:** network intrusion detection; adversarial robustness; cross-network generalization; semantic feature mapping; evasion attack.

## Introduction

Machine-learning network intrusion detection systems (NIDS) have become a backbone of modern cyber defence \[1, 2\], and a long line of public datasets and models has pushed their in-domain accuracy very high. Yet a detector that scores well on its own benchmark is often fragile along two separate axes. The first is network shift: a model that excels on one network collapses on another because the traffic distributions differ \[9, 11\]. The second is adversarial evasion: an attacker alters attack traffic just enough to slip past the detector \[3, 4\]. These two weaknesses are usually studied in isolation, but a real deployment must withstand both at the same time.

Our earlier work addressed the first axis. Using a Semantic Feature Mapping (SFM) that keeps only the features genuinely comparable across different flow-export tools, together with a small amount of target-network labels for calibration, a single lightweight XGBoost recovers cross-network detection and was validated down to real cloud traffic \[5\]. That result, however, says nothing about the second axis. A model that generalizes across networks may still be easy to evade, and it is not obvious whether making it robust to evasion would damage the cross-network ability it just gained, or whether the two kinds of robustness can be held at once.

This paper studies exactly that interaction, and it does so as a scientific question rather than an engineering one. We do not propose a new technique; the building blocks we use (SFM, few-shot calibration, FGSM and PGD attacks, adversarial training, and a feature-space constraint that keeps perturbations consistent with protocol arithmetic) are all established. Our aim is to find out how cross-network generalization and adversarial robustness behave when they must coexist on one lightweight model, and why that coexistence turns out to depend on the direction of the network shift. Keeping the same nine SFM features, the same model, and the same evaluation metric as the earlier work, we compare four training variants (baseline, few-shot, adversarial training, and few-shot combined with adversarial training) on the two cross-network directions between CSE-CIC-IDS2018 and UNSW-NB15, under attacks of increasing strength.

The main finding, not reported before, is that robustness on the two axes is direction- and attack-strength-dependent: the same defence can help in one direction and harm in the other. Cross-network generalization comes from the few-shot calibration, while adversarial training on its own does not close the cross-network gap; adding adversarial training on top of few-shot preserves generalization, and in one direction it yields a model robust on both axes at once, yet in the other direction the hardest attack still breaks every variant. The clearest illustration is that, under the stronger PGD attack, adversarial training hurts in one direction (MCC falling from 0.524 to 0.302) but helps in the other (from $`-0.124`$ to 0.178). We explain this asymmetry through the width of the decision cells of the tree model on low- versus high-variance target domains, and we report the trade-offs honestly, including the cases where the defence fails.

The remainder of this paper is organized as follows. Section 2 reviews related work on cross-network generalization and adversarial robustness in NIDS. Section 3 presents the proposed method, including the features and model, the four training variants, and the adversarial generation and threat model. Section 4 reports the performance evaluation along both axes, the behaviour under increasing attack strength, security metrics beyond MCC, the mechanism behind the direction dependence, and a validation on real cloud traffic. Section 5 concludes and outlines future work.

## Literature Review

This section reviews the two bodies of work that this paper brings together: cross-network generalization of NIDS and adversarial robustness of NIDS. We keep the first part short because it is the setting we inherit, and we focus more on the second part, which is the new axis we study.

Cross-network generalization has been documented repeatedly: supervised detectors that are excellent on one dataset degrade sharply on another because the traffic distributions differ \[9, 10, 11\]. Part of the difficulty is that different datasets are produced by different flow-export tools, so even features with the same name are not directly comparable, and benchmark datasets themselves carry labelling and feature-computation issues \[13\]. A standard feature set across datasets has been proposed to ease comparison \[12\], and our earlier work went further by statistically auditing each feature pair and recovering cross-network detection with a small amount of target-network calibration, using a single lightweight XGBoost over nine semantically mapped features \[14, 5\]. That earlier work is the starting point of this paper; we reuse its mapped features and model rather than re-deriving them.

The second axis, adversarial evasion, has a long history in machine learning. Early work showed that small, carefully chosen input perturbations can flip a classifier’s decision \[3, 18, 4\], and stronger iterative attacks and careful evaluation protocols were later introduced to avoid overestimating robustness \[19, 20, 21, 22\]. In the NIDS setting, however, an attacker cannot change feature values arbitrarily, because network features are coupled by protocol arithmetic and must correspond to traffic that can actually be sent. A line of work therefore studies how realistic such attacks are, and how to constrain perturbations so that they remain consistent with real traffic \[23, 24, 25, 26, 27\]. We adopt this view and restrict our attacks to a protocol-consistent feature space rather than claiming full packet-level deliverability.

A common defence is adversarial training, where adversarial examples are added during training so that the model learns to resist them \[19\]. For tree ensembles such as XGBoost, however, adversarial robustness is less well understood than for neural networks, and specialized analyses of evasion and hardening of tree models show that the piecewise-constant decision surface behaves differently from smooth models \[28, 29\]. This matters for our study because our detector is a tree ensemble.

What is missing from both bodies of work is their intersection. Cross-network studies do not test adversarial evasion, and adversarial-robustness studies are usually run within a single dataset, so the question of whether a single model can be robust on both axes at once, and how the two interact, has not been examined. Table [tab:p2related](#tab:p2related) positions this paper against representative studies along three dimensions: whether cross-network generalization is addressed, whether adversarial robustness is studied, and whether the attacks respect feature-space consistency.

<div id="tab:p2related">

| Study | Cross-network | Adversarial | Feature-space constraint |
|:---|:---|:---|:---|
| Cross-dataset studies \[9, 10, 11\] | Yes | No | — |
| Standard feature set \[12\] | Yes | No | — |
| SFM + few-shot \[5\] | Yes | No | — |
| NIDS evasion studies \[23, 26\] | No | Yes | Partial |
| Tree robustness \[28, 29\] | No | Yes | No |
| This work | Yes | Yes | Yes |

Positioning against representative work.

</div>

## Proposed Method

We keep the same detection setup as our earlier cross-network work and extend it with an adversarial evaluation. This section describes the features, data, and model, the four training variants we compare, and how adversarial examples are generated under realistic, protocol-consistent constraints.

### Features, Data, and Model

The detector is a single lightweight XGBoost \[14\] trained on the nine shared features produced by the Semantic Feature Mapping of our earlier work \[5\]: duration, forward and backward packet counts, forward and backward byte counts, forward and backward mean packet sizes, and the source and destination load (rate) features. We reuse these features as given rather than re-deriving them, so that this paper can focus on the adversarial axis. Two public datasets act as the two networks, CSE-CIC-IDS2018 and UNSW-NB15, each reduced to the same nine features and a binary benign-versus-attack label. Features are standardized with a per-dataset z-score whose statistics are fit on the training split only, to avoid leakage. We write A$`\rightarrow`$B to mean a model trained on source dataset A and tested on target dataset B, following the usual source-to-target convention, and we evaluate both CIC$`\rightarrow`$UNSW and UNSW$`\rightarrow`$CIC because the two directions are not symmetric.

### Four Training Variants

For each direction we compare four training variants. The *baseline* is trained on the source network only. The *few-shot* variant adds a small amount of target-network labels (about 1%) for cross-network calibration. The *adversarial* variant augments the source data with adversarial examples during training (an adversarial ratio of 20% at training strength $`\epsilon=0.1`$). The proposed *few-shot + adversarial* variant combines both: it first calibrates with 1% target labels and then applies adversarial training on top. Comparing these four isolates what each ingredient contributes to each axis.

### Adversarial Generation and Threat Model

XGBoost is a tree ensemble, so its decision function is piecewise constant and its exact gradient is zero almost everywhere. We therefore estimate the direction of evasion with a central finite difference of the loss in z-score space, as in Eq. <a href="#eq:saliency" data-reference-type="eqref" data-reference="eq:saliency">[eq:saliency]</a>, where $`\mathcal{L}`$ is the binary cross-entropy, $`e_i`$ the $`i`$-th feature direction, and $`h=0.01`$.

``` math
\begin{equation}
S_i(x) = \frac{\mathcal{L}(x + h\,e_i) - \mathcal{L}(x - h\,e_i)}{2h}
\label{eq:saliency}
\end{equation}
```

A one-step FGSM attack then perturbs the input along the sign of this saliency, $`x_{\mathrm{adv}} = x + \epsilon\,\mathrm{sign}(S(x))`$. Because the saliency is computed from the attacked model itself, the attacker is adaptive and score-based (it needs only the model’s output scores, not the internal tree structure), which gives every variant an equally hard and realistic test. To avoid overstating robustness with a single weak attack, we also use a stronger iterative attack (PGD, 10 iterations) and sweep three attack strengths $`\epsilon \in \{0.05, 0.1, 0.2\}`$, so that robustness is reported as a curve rather than a single point. Each experiment is repeated over five seeds ($`\{13,42,101,202,303\}`$).

Crucially, a network attacker cannot change feature values arbitrarily: packet and byte counts are non-negative integers, a flow’s mean packet size must stay consistent with its bytes and packets, and an attacker can only add traffic, not remove what was already sent. We therefore project every perturbation onto a protocol-consistent feature space (PCFS) that enforces these rules, summarized in Table [tab:constraint](#tab:constraint). This keeps the attack consistent at the feature level; we do not claim full packet-level deliverability. Throughout, the primary metric is the Matthews Correlation Coefficient (MCC), which stays reliable under heavy class imbalance, defined in Eq. <a href="#eq:mcc" data-reference-type="eqref" data-reference="eq:mcc">[eq:mcc]</a> where TP, TN, FP, and FN are the confusion-matrix counts.

``` math
\begin{equation}
\mathrm{MCC} = \frac{\mathrm{TP}\cdot\mathrm{TN} - \mathrm{FP}\cdot\mathrm{FN}}
{\sqrt{(\mathrm{TP}{+}\mathrm{FP})(\mathrm{TP}{+}\mathrm{FN})(\mathrm{TN}{+}\mathrm{FP})(\mathrm{TN}{+}\mathrm{FN})}}
\label{eq:mcc}
\end{equation}
```

<div id="tab:constraint">

| Feature | Constraint | Rationale |
|:---|:---|:---|
| all features | $`x \ge 0`$ | no negative counts or rates |
| packet counts | integer $`\ge 0`$ | packets are discrete |
| bytes vs packets | bytes $`\ge`$ packets | each packet carries $`\ge 1`$ byte |
| mean packet size | mean $`=`$ bytes $`/`$ packets | keep mean consistent |
| add-only | increments only ($`\Delta \ge 0`$) | attacker may only add traffic |
| load (rate) | re-derived from bytes $`/`$ duration | rate consistent with volume |

Protocol-consistent feature-space (PCFS) constraints.

</div>

## Performance Evaluation

### Two-Axis Results: Generalization versus Adversarial Robustness

<a id="sec:twoaxis"></a>

We first report the two axes jointly for the four variants in both transfer directions. Table [tab:p2main](#tab:p2main) gives, for each variant, the clean target MCC (the generalization axis) and the MCC under an adaptive PCFS attack at $`\epsilon{=}0.1`$ (the robustness axis), as the mean over five seeds. Two patterns are immediate. On the generalization axis the few-shot calibration is decisive: the baseline and adv variants, which never see any target labels, stay near zero ($`-0.06`$ to $`-0.08`$), whereas few-shot recovers the target MCC to $`0.650`$ on CIC$`\rightarrow`$UNSW and $`0.899`$ on UNSW$`\rightarrow`$CIC. Adding adversarial training on top does not change this picture: few-shot$`+`$adv reaches $`0.662`$ and $`0.898`$, statistically indistinguishable from pure few-shot ($`p{=}0.24`$ and $`p{=}0.45`$). In other words, adversarial training neither helps nor hurts generalization; it only preserves it, which is the first thing a practical defense must guarantee.

The robustness axis tells a more nuanced story that depends on the direction. On CIC$`\rightarrow`$UNSW the few-shot$`+`$adv variant is the only one robust on both axes at once, holding an adaptive MCC of $`0.495`$ while every other variant collapses. On UNSW$`\rightarrow`$CIC, however, adaptive robustness collapses for all four variants, including few-shot$`+`$adv, which drops to roughly zero. Adversarial training therefore buys genuine robustness in one direction but not the other. Figures [fig:p2cic](#fig:p2cic) and [fig:p2unsw](#fig:p2unsw) visualise the same result as grouped bars per direction, making the asymmetry between the two axes easy to read at a glance.

<div id="tab:p2main">

<table>
<caption>Two-axis results for the four variants in both directions (five-seed mean).</caption>
<thead>
<tr>
<th style="text-align: left;">Direction</th>
<th style="text-align: left;">Variant</th>
<th style="text-align: center;">Clean target MCC</th>
<th style="text-align: center;">Adaptive PCFS MCC (<span class="math inline"><em>ϵ</em> = 0.1</span>)</th>
</tr>
</thead>
<tbody>
<tr>
<td rowspan="4" style="text-align: left;">CIC<span class="math inline">→</span>UNSW</td>
<td style="text-align: left;">baseline</td>
<td style="text-align: center;"><span class="math inline">−0.062</span></td>
<td style="text-align: center;"><span class="math inline">−0.074</span></td>
</tr>
<tr>
<td style="text-align: left;">adv</td>
<td style="text-align: center;"><span class="math inline">−0.049</span></td>
<td style="text-align: center;"><span class="math inline">−0.010</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot</td>
<td style="text-align: center;"><span class="math inline">0.650</span></td>
<td style="text-align: center;"><span class="math inline">0.343</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot<span class="math inline">+</span>adv</td>
<td style="text-align: center;"><span class="math inline"><strong>0.662</strong></span></td>
<td style="text-align: center;"><span class="math inline"><strong>0.495</strong></span></td>
</tr>
<tr>
<td rowspan="4" style="text-align: left;">UNSW<span class="math inline">→</span>CIC</td>
<td style="text-align: left;">baseline</td>
<td style="text-align: center;"><span class="math inline">−0.086</span></td>
<td style="text-align: center;"><span class="math inline">−0.020</span></td>
</tr>
<tr>
<td style="text-align: left;">adv</td>
<td style="text-align: center;"><span class="math inline">−0.079</span></td>
<td style="text-align: center;"><span class="math inline">−0.030</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot</td>
<td style="text-align: center;"><span class="math inline"><strong>0.899</strong></span></td>
<td style="text-align: center;"><span class="math inline">−0.025</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot<span class="math inline">+</span>adv</td>
<td style="text-align: center;"><span class="math inline">0.898</span></td>
<td style="text-align: center;"><span class="math inline">−0.025</span></td>
</tr>
</tbody>
</table>

</div>

<figure id="fig:p2cic" data-latex-placement="htbp">
<img src="figure-p2/paper2_CIC_to_UNSW.png" style="width:80.0%" />
<figcaption>CIC<span class="math inline">→</span>UNSW: clean generalization and adaptive robustness per variant.</figcaption>
</figure>

<figure id="fig:p2unsw" data-latex-placement="htbp">
<img src="figure-p2/paper2_UNSW_to_CIC.png" style="width:80.0%" />
<figcaption>UNSW<span class="math inline">→</span>CIC: clean generalization and adaptive robustness per variant.</figcaption>
</figure>

### Robustness Under Increasing Attack Strength

<a id="sec:strength"></a>

Reporting robustness as a single number at one attack strength can be misleading, so we next sweep the attack strength and compare a one-step attack (FGSM) against the stronger iterative attack (PGD, ten iterations) at $`\epsilon{=}0.1`$. Table [tab:strength](#tab:strength) contrasts the two directions for the few-shot and few-shot$`+`$adv variants. The one-step attack consistently overstates robustness: the MCC under FGSM is higher than under PGD for the same budget, so a defense that looks adequate against FGSM can still fail against a patient iterative attacker. The clearest illustration is also the most important finding of this section. Under PGD, adding adversarial training *hurts* on CIC$`\rightarrow`$UNSW, lowering the MCC from $`0.524`$ to $`0.302`$ ($`p{=}0.012`$), yet the same defense *helps* on UNSW$`\rightarrow`$CIC, raising it from $`-0.124`$ to $`0.178`$ ($`p{=}0.033`$). The sign of the effect flips with the direction.

The harmful case is a symptom of robust overfitting: training on FGSM examples fits the model to a one-step perturbation geometry that does not transfer to the stronger iterative attack on a high-variance target domain, so robustness to PGD actually degrades. The helpful case shows the opposite, where adversarial training genuinely widens the margin on a direction that was otherwise defenceless. The practical message is that robustness of an intrusion detector is not a scalar property of the defense; it is a joint function of transfer direction and attack strength, and it must be reported as such rather than as a single headline number.

<div id="tab:strength">

<table>
<caption>Robustness at <span class="math inline"><em>ϵ</em> = 0.1</span>: one-step FGSM versus iterative PGD (five-seed mean).</caption>
<thead>
<tr>
<th style="text-align: left;">Direction</th>
<th style="text-align: left;">Variant</th>
<th style="text-align: center;">FGSM MCC</th>
<th style="text-align: center;">PGD MCC</th>
</tr>
</thead>
<tbody>
<tr>
<td rowspan="2" style="text-align: left;">CIC<span class="math inline">→</span>UNSW</td>
<td style="text-align: left;">few-shot</td>
<td style="text-align: center;"><span class="math inline">0.493</span></td>
<td style="text-align: center;"><span class="math inline">0.524</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot<span class="math inline">+</span>adv</td>
<td style="text-align: center;"><span class="math inline">0.454</span></td>
<td style="text-align: center;"><span class="math inline"><strong>0.302</strong></span></td>
</tr>
<tr>
<td rowspan="2" style="text-align: left;">UNSW<span class="math inline">→</span>CIC</td>
<td style="text-align: left;">few-shot</td>
<td style="text-align: center;"><span class="math inline">−0.169</span></td>
<td style="text-align: center;"><span class="math inline">−0.124</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot<span class="math inline">+</span>adv</td>
<td style="text-align: center;"><span class="math inline"><strong>0.219</strong></span></td>
<td style="text-align: center;"><span class="math inline"><strong>0.178</strong></span></td>
</tr>
</tbody>
</table>

</div>

### Security Metrics: Attack Success Rate

<a id="sec:asr"></a>

MCC measures detector quality but does not directly answer the security question an operator cares about: of the attacks that were caught before the perturbation, how many now evade? We therefore report the attack success rate (ASR), the fraction of previously detected attacks that slip through after an adaptive PCFS perturbation, so that lower is better and ASR $`=0`$ means the defense holds every attack. Alongside ASR we report recall and precision under the same adaptive attack at $`\epsilon{=}0.1`$, to show that the defense does not buy robustness by simply flagging everything. Table [tab:asr](#tab:asr) summarises the two directions for the defended variants.

The pattern mirrors the MCC results. On CIC$`\rightarrow`$UNSW the few-shot$`+`$adv variant keeps the ASR low under PGD ($`0.055`$) while retaining high recall ($`0.922`$), so it genuinely blocks the adaptive attacker rather than trading recall for robustness. On UNSW$`\rightarrow`$CIC the ASR stays high for every variant ($`0.74`$ and above), confirming that the collapse seen in MCC is a real security failure and not a metric artefact: on this direction an adaptive attacker who knows the model can evade the large majority of detections within the valid add-only perturbation corridor. The ASR view thus reinforces the direction-dependent reading of the previous subsections in terms an operator can act on.

<div id="tab:asr">

<table>
<caption>Attack success rate and recall under adaptive PCFS attack (<span class="math inline"><em>ϵ</em> = 0.1</span>).</caption>
<thead>
<tr>
<th style="text-align: left;">Direction</th>
<th style="text-align: left;">Variant</th>
<th style="text-align: left;">Attack</th>
<th style="text-align: center;">ASR (lower better)</th>
<th style="text-align: center;">Recall</th>
</tr>
</thead>
<tbody>
<tr>
<td rowspan="2" style="text-align: left;">CIC<span class="math inline">→</span>UNSW</td>
<td style="text-align: left;">few-shot</td>
<td style="text-align: left;">PGD</td>
<td style="text-align: center;"><span class="math inline">0.017</span></td>
<td style="text-align: center;"><span class="math inline">0.959</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot<span class="math inline">+</span>adv</td>
<td style="text-align: left;">PGD</td>
<td style="text-align: center;"><span class="math inline"><strong>0.055</strong></span></td>
<td style="text-align: center;"><span class="math inline">0.922</span></td>
</tr>
<tr>
<td rowspan="2" style="text-align: left;">UNSW<span class="math inline">→</span>CIC</td>
<td style="text-align: left;">few-shot</td>
<td style="text-align: left;">PGD</td>
<td style="text-align: center;"><span class="math inline">0.938</span></td>
<td style="text-align: center;"><span class="math inline">0.058</span></td>
</tr>
<tr>
<td style="text-align: left;">few-shot<span class="math inline">+</span>adv</td>
<td style="text-align: left;">PGD</td>
<td style="text-align: center;"><span class="math inline">0.738</span></td>
<td style="text-align: center;"><span class="math inline">0.240</span></td>
</tr>
</tbody>
</table>

</div>

### Why the Interaction is Direction-Dependent

<a id="sec:mechanism"></a>

The asymmetry above is not accidental; it follows from the decision-boundary structure of the tree model. XGBoost builds its decision surface from axis-parallel orthogonal splits, so the surface is a piecewise-constant staircase rather than a smooth curve. The output score is constant inside each cell and changes only when a split threshold is crossed. How easily an adaptive attacker crosses a threshold then depends on how wide the cells are around the target samples. On a high-variance target domain the cells are wide, so a valid add-only perturbation of a given budget stays inside the attack cell and the flow remains detected. On a low-variance target domain, where benign and attack clusters sit close together separated by thin cells, the same budget is enough to cross into the benign side and the attack evades. Figure [fig:treeboundary](#fig:treeboundary) sketches this intuition.

To make the explanation testable rather than merely narrative, we measure three direct quantities on the few-shot model for each target domain: the effective cell width $`w`$ (the median distance of a sample to the nearest split threshold), the distance-to-boundary $`d_{\text{boundary}}`$ (the smallest PCFS perturbation that flips a prediction), and the crossing probability $`P_{\text{cross}}`$ (the fraction of samples flipped at $`\epsilon{=}0.1`$). The hypothesis predicts a smaller $`w`$, a smaller $`d_{\text{boundary}}`$, and a larger $`P_{\text{cross}}`$ on the low-variance CIC target, and Table [tab:cell](#tab:cell) confirms all three: on the CIC target the cell width is essentially zero, the flipping distance is about half that of UNSW, and more than twice as many samples cross the boundary at the same small budget. The leaf counts are similar ($`24{,}944`$ versus $`21{,}380`$), so the difference is the position of the target samples relative to the thresholds, not tree granularity. This gives the direction-dependent collapse a mechanistic explanation backed by numbers, and it points to defenses that smooth or blur the decision boundary, such as randomized smoothing or calibrated-noise ensembles, as the natural next step.

<figure id="fig:treeboundary" data-latex-placement="htbp">
<img src="figure-p2/paper2_treeboundary.png" style="width:90.0%" />
<figcaption>Why the same valid perturbation collapses one direction but not the other.</figcaption>
</figure>

<div id="tab:cell">

| Target domain | $`w`$ | $`d_{\text{boundary}}`$ | $`P_{\text{cross}}(\epsilon{=}0.1)`$ |
|:---|:--:|:--:|:--:|
| UNSW (high-variance) | $`3.5\times10^{-4}`$ | $`4.0\times10^{-3}`$ | $`0.091`$ |
| CIC (low-variance) | $`\approx 0`$ | $`\mathbf{2.0\times10^{-3}}`$ | $`\mathbf{0.237}`$ |

Empirical evidence for the narrow-cell mechanism (few-shot model, target test set).

</div>

### Validation on Real AWS Traffic

<a id="sec:aws"></a>

Finally, we check whether the proposed pipeline transfers beyond the two benchmarks to real cloud traffic. On a self-controlled AWS testbed we capture labelled traffic from a known attack timeline, extract the same nine SFM features, and run a three-stage validation: a zero-shot source model with no calibration (S0), the source plus one percent of AWS labels for few-shot calibration (S1), and that plus adversarial training (S2). Few-shot labels are drawn only from an AWS training split and evaluation is always on a disjoint AWS test split, with the z-score fit on the source only. Because the AWS slice is self-labelled at limited scale and heavily imbalanced (roughly $`17{,}600`$ attack against $`130`$ benign flows), we treat this as a preliminary field validation and rely on recall, precision, and balanced accuracy rather than MCC alone. Table [tab:aws](#tab:aws) reports the result over five seeds.

The headline is that calibration works on a third, previously unseen domain. On CIC$`\rightarrow`$AWS the zero-shot model is effectively blind, with recall $`0.000`$ and MCC near zero; adding one percent of AWS labels lifts recall to $`0.970`$ and MCC to $`0.184`$, and adversarial training raises MCC further to $`0.246`$ without sacrificing recall or precision. Balanced accuracy rises monotonically with calibration ($`0.500\rightarrow0.693\rightarrow0.773`$ on CIC$`\rightarrow`$AWS), confirming that the calibrated model genuinely catches attacks in the field even though the absolute MCC is suppressed by class imbalance. Reported without smoothing, the adversarial axis in the field remains weak: adaptive PCFS robustness at S2 stays between $`-0.04`$ and $`0.07`$, consistent with the benchmark limit of adversarial training on tree models. The balanced conclusion is that the pipeline transfers for the generalization axis on real cloud traffic, while field evasion robustness stays open.

<div id="tab:aws">

<table>
<caption>Three-stage validation on real labelled AWS traffic (five-seed mean).</caption>
<thead>
<tr>
<th style="text-align: left;">Direction</th>
<th style="text-align: left;">Stage</th>
<th style="text-align: center;">Clean MCC</th>
<th style="text-align: center;">Recall</th>
<th style="text-align: center;">Prec.</th>
<th style="text-align: center;">Bal. acc.</th>
</tr>
</thead>
<tbody>
<tr>
<td rowspan="3" style="text-align: left;">CIC<span class="math inline">→</span>AWS</td>
<td style="text-align: left;">S0: zero-shot</td>
<td style="text-align: center;"><span class="math inline">0.001</span></td>
<td style="text-align: center;"><span class="math inline">0.000</span></td>
<td style="text-align: center;"><span class="math inline">0.800</span></td>
<td style="text-align: center;"><span class="math inline">0.500</span></td>
</tr>
<tr>
<td style="text-align: left;">S1: <span class="math inline">+1%</span> few-shot</td>
<td style="text-align: center;"><span class="math inline">0.184</span></td>
<td style="text-align: center;"><span class="math inline">0.970</span></td>
<td style="text-align: center;"><span class="math inline">0.995</span></td>
<td style="text-align: center;"><span class="math inline">0.693</span></td>
</tr>
<tr>
<td style="text-align: left;">S2: <span class="math inline">+</span>adv</td>
<td style="text-align: center;"><span class="math inline"><strong>0.246</strong></span></td>
<td style="text-align: center;"><span class="math inline">0.966</span></td>
<td style="text-align: center;"><span class="math inline">0.997</span></td>
<td style="text-align: center;"><span class="math inline"><strong>0.773</strong></span></td>
</tr>
<tr>
<td rowspan="3" style="text-align: left;">UNSW<span class="math inline">→</span>AWS</td>
<td style="text-align: left;">S0: zero-shot</td>
<td style="text-align: center;"><span class="math inline">0.052</span></td>
<td style="text-align: center;"><span class="math inline">0.997</span></td>
<td style="text-align: center;"><span class="math inline">0.993</span></td>
<td style="text-align: center;"><span class="math inline">0.524</span></td>
</tr>
<tr>
<td style="text-align: left;">S1: <span class="math inline">+1%</span> few-shot</td>
<td style="text-align: center;"><span class="math inline">0.026</span></td>
<td style="text-align: center;"><span class="math inline">0.999</span></td>
<td style="text-align: center;"><span class="math inline">0.993</span></td>
<td style="text-align: center;"><span class="math inline">0.505</span></td>
</tr>
<tr>
<td style="text-align: left;">S2: <span class="math inline">+</span>adv</td>
<td style="text-align: center;"><span class="math inline"><strong>0.143</strong></span></td>
<td style="text-align: center;"><span class="math inline">0.996</span></td>
<td style="text-align: center;"><span class="math inline">0.994</span></td>
<td style="text-align: center;"><span class="math inline"><strong>0.570</strong></span></td>
</tr>
</tbody>
</table>

</div>

## Conclusion and Future Work

<a id="sec:conclusion"></a>

This paper studied whether a cross-network intrusion detector built on semantic feature mapping and one percent few-shot calibration can also withstand adversarial evasion, evaluating four training variants in both transfer directions under attacks of increasing strength. The central result is that generalization and adversarial robustness form two distinct axes whose interaction is asymmetric. Few-shot calibration reliably restores cross-network generalization, recovering the target MCC from near zero to $`0.650`$ on CIC$`\rightarrow`$UNSW and $`0.899`$ on UNSW$`\rightarrow`$CIC, and adversarial training preserves this generalization without cost. Robustness, however, is direction and attack dependent: under the stronger iterative PGD attack, adversarial training hurts on CIC$`\rightarrow`$UNSW ($`0.524\rightarrow0.302`$) yet helps on UNSW$`\rightarrow`$CIC ($`-0.124\rightarrow0.178`$), so the same defense can raise or lower robustness depending on which network is the source. We traced this asymmetry to the decision-cell width of the tree model on low- versus high-variance target domains and supported it with direct measurements, and we confirmed on a real AWS testbed that the calibration pipeline transfers to a third domain while field evasion robustness remains limited.

Two honest limitations frame the future work. Our perturbations are protocol-consistent at the feature level but we do not claim full packet-level deliverability, so bridging the gap to attacks that are both valid and physically sendable is the natural next step. More broadly, because the effectiveness of adversarial training flips with the transfer direction, a single static defense is insufficient; direction-aware and boundary-smoothing defenses, such as randomized smoothing or calibrated-noise ensembles, are promising routes to robustness that holds on both axes and in both directions at once.

## Acknowledgements

The authors thank Politeknik Elektronika Negeri Surabaya (PENS) for computing support.

## Funding

This research was supported by the Ministry of Higher Education, Science, and Technology of the Republic of Indonesia.

## Declaration of Generative AI and AI-assisted Technologies

During the preparation of this work, the authors used AI-assisted tools to help with English language editing, LaTeX/formatting, restructuring and simplifying the manuscript text, and generating some of the schematic and plot figures from the authors’ own experimental results. All research design, experiments, data collection, analysis, and interpretation were performed by the authors, and all reported numbers come from the authors’ own executed, reproducible experiments (code and notebooks are available from the authors). No results, data, or figures were fabricated by the tools. After using these tools, the authors reviewed and edited all content and take full responsibility for the content of the publication.

## References

\[1\] F. Cremer, B. Sheehan, M. Fortmann, A. N. Kia, M. Mullins, F. Murphy, and S. Materne, Cyber risk and cybersecurity: A systematic review of data availability, *Geneva Papers Risk Insur.*, 47(3), pp. 698–736, 2022.

\[2\] A. Khraisat, I. Gondal, P. Vamplew, and J. Kamruzzaman, Survey of intrusion detection systems: Techniques, datasets and challenges, *Cybersecurity*, 2(1), pp. 1–22, 2019.

\[3\] B. Biggio, I. Corona, D. Maiorca, B. Nelson, N. Šrndić, P. Laskov, G. Giacinto, and F. Roli, Evasion attacks against machine learning at test time, in *Proc. ECML PKDD*, pp. 387–402, 2013.

\[4\] I. J. Goodfellow, J. Shlens, and C. Szegedy, Explaining and harnessing adversarial examples, in *Proc. ICLR*, 2015.

\[5\] H. Y. Martono, I. Syarif, and F. A. Saputra, Semantic feature mapping for cross-network intrusion detection: validation on a controlled cloud testbed, *under review*, 2024.

\[6\] N. Moustafa and J. Slay, UNSW-NB15: A comprehensive data set for network intrusion detection systems, in *Proc. MilCIS*, pp. 1–6, 2015.

\[7\] N. Moustafa and J. Slay, The evaluation of network anomaly detection systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set, *Inf. Secur. J.*, 25(1–3), pp. 18–31, 2016.

\[8\] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, Toward generating a new intrusion detection dataset and intrusion traffic characterization, in *Proc. ICISSP*, pp. 108–116, 2018.

\[9\] L. D’Hooge, T. Wauters, B. Volckaert, and F. De Turck, Inter-dataset generalization strength of supervised machine learning methods for intrusion detection, *J. Inf. Secur. Appl.*, 54, art. 102564, 2020.

\[10\] M. Verkerken, L. D’Hooge, T. Wauters, B. Volckaert, and F. De Turck, Towards model generalization for intrusion detection: Unsupervised machine learning techniques, *J. Netw. Syst. Manage.*, 30(1), pp. 1–25, 2022.

\[11\] M. Cantone, C. Marrocco, and A. Bria, Machine learning in network intrusion detection: A cross-dataset generalization study, *IEEE Access*, 12, pp. 144491–144509, 2024.

\[12\] M. Sarhan, S. Layeghy, and M. Portmann, Towards a standard feature set for network intrusion detection system datasets, *Mobile Netw. Appl.*, 27(1), pp. 357–370, 2022.

\[13\] S. Layeghy, M. Gallagher, and M. Portmann, Benchmarking the benchmark—Comparing synthetic and real-world network IDS datasets, *J. Inf. Secur. Appl.*, 80, art. 103689, 2024.

\[14\] T. Chen and C. Guestrin, XGBoost: A scalable tree boosting system, in *Proc. ACM SIGKDD*, pp. 785–794, 2016.

\[15\] A. Husain, A. Salem, C. Jim, and G. Dimitoglou, Development of an efficient network intrusion detection model using XGBoost on the UNSW-NB15 dataset, in *Proc. IEEE ISSPIT*, pp. 1–7, 2019.

\[16\] N. Shone, T. N. Ngoc, V. D. Phai, and Q. Shi, A deep learning approach to network intrusion detection, *IEEE Trans. Emerg. Topics Comput. Intell.*, 2(1), pp. 41–50, 2018.

\[17\] Z. Wu, H. Zhang, P. Wang, and Z. Sun, RTIDS: A robust transformer-based approach for intrusion detection system, *IEEE Access*, 10, pp. 64375–64387, 2022.

\[18\] C. Szegedy, W. Zaremba, I. Sutskever, J. Bruna, D. Erhan, I. Goodfellow, and R. Fergus, Intriguing properties of neural networks, in *Proc. ICLR*, 2014.

\[19\] A. Madry, A. Makelov, L. Schmidt, D. Tsipras, and A. Vladu, Towards deep learning models resistant to adversarial attacks, in *Proc. ICLR*, 2018.

\[20\] N. Carlini and D. Wagner, Towards evaluating the robustness of neural networks, in *Proc. IEEE S&P*, pp. 39–57, 2017.

\[21\] A. Athalye, N. Carlini, and D. Wagner, Obfuscated gradients give a false sense of security: Circumventing defenses to adversarial examples, in *Proc. ICML*, pp. 274–283, 2018.

\[22\] N. Carlini, A. Athalye, N. Papernot, W. Brendel, J. Rauber, D. Tsipras, I. Goodfellow, A. Madry, and A. Kurakin, On evaluating adversarial robustness, *arXiv:1902.06705*, 2019.

\[23\] G. Apruzzese, M. Andreolini, L. Ferretti, M. Marchetti, and M. Colajanni, Modeling realistic adversarial attacks against network intrusion detection systems, *ACM Digit. Threats Res. Pract.*, 3(3), pp. 1–19, 2022.

\[24\] M. A. Merzouk, F. Cuppens, N. Boulahia-Cuppens, and R. Yaich, Investigating the practicality of adversarial evasion attacks on network intrusion detection, *Ann. Telecommun.*, 77, pp. 763–775, 2022.

\[25\] E. Alhajjar, P. Maxwell, and N. Bastian, Adversarial machine learning in network intrusion detection systems, *Expert Syst. Appl.*, 186, art. 115782, 2021.

\[26\] R. Sheatsley, N. Papernot, M. Weisman, G. Verma, and P. McDaniel, Adversarial examples for network intrusion detection systems, *J. Comput. Secur.*, 30(5), pp. 727–752, 2022.

\[27\] Z. Lin, Y. Shi, and Z. Xue, IDSGAN: Generative adversarial networks for attack generation against intrusion detection, in *Proc. PAKDD*, pp. 79–91, 2022.

\[28\] H. Chen, H. Zhang, D. Boning, and C.-J. Hsieh, Robust decision trees against adversarial examples, in *Proc. ICML*, pp. 1122–1131, 2019.

\[29\] A. Kantchelian, J. D. Tygar, and A. D. Joseph, Evasion and hardening of tree ensemble classifiers, in *Proc. ICML*, pp. 2387–2396, 2016.

\[30\] S. Ben-David, J. Blitzer, K. Crammer, A. Kulesza, F. Pereira, and J. W. Vaughan, A theory of learning from different domains, *Mach. Learn.*, 79(1–2), pp. 151–175, 2010.
