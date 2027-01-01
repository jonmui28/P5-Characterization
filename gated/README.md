# Can diffraction improve a 32-composition search?

**In the held-out experiment, using diffraction when it predicted past purchases more accurately did not consistently find a better composition.** The policy bought the same 32-site set as composition alone on 346 of 400 starts. In the 54 that ended with different sets it improved the best true conductivity once, made it worse six times and left it tied 47 times.

V3 designed and executed five experiments on Locust, using a total of 600 independently generated libraries, 1,200 matched starts, 4,800 policy searches and 153,600 simulated composition purchases. Five MLflow records were verified by readback. It changed one part of the design after each of the first three experiments and then chose a previously tested rule for the final one. It froze the design before seeing any of the final 200 libraries. The five-experiment allocation is complete. There were **no physical experiments**. All conductivity and diffraction signals here are synthetic.

![Five rounds of gate activity, changed decisions and uncertainty in best-site differences](study.png)

## How v3 adapted

| Round | Change motivated by the preceding evidence | Gate openings | Different proposals taken | Better / tied / worse than C |
|---|---|---:|---:|---:|
| 1 | Require 5% lower cumulative absolute prediction error after six adaptive readings, using both shared prediction and a boundary bonus. | 0 | 0 | 0 / 200 / 0 |
| 2 | The gate stayed closed. Keep the model and allow any strict improvement in prediction error. | 971 | 443 | 9 / 178 / 13 |
| 3 | Both interior means were negative. Remove the phase-boundary bonus to test whether it diverted the search. | 882 | 82 | 1 / 196 / 3 |
| 4 | Shared prediction seldom changed the next purchase. Let the rule switch after four forecasts instead of six. | 980 | 90 | 0 / 199 / 1 |
| 5 | Repeat round 3 exactly, with six forecasts and no bonus. Use 40 fresh libraries in each family. | 1,741 | 165 | 1 / 393 / 6 |

Rounds 1 through 4 each had 4,800 adaptive decisions in the aligned gate arm. Round 5 had 9,600. Counts describe the observed paths. Each consecutive round used different libraries. Changes across rounds can reflect the draw of libraries as well as the design. Within a round, all strategies shared the starting compositions and underlying readings. The five families have separate estimates. The table totals are descriptive.

The first gate provides a check on the implementation. In the prediction logs the largest eligible relative reduction in mean absolute prediction error was 3.72%. An improvement above zero occurred at least once on 109 of 200 paths. A 5% threshold excluded all of them. This diagnostic uses the original forecasts. Round 2 tested the relaxed policy on fresh data.

## What happened on fresh data

The confirmation used model S, which fits the property jointly with two summary variables from previously acquired profiles. It waited for six prospective comparisons and switched only when that model had strictly lower cumulative mean absolute error. On each of the 400 gated paths it made 24 adaptive decisions after eight common starts.

| Simulated peak and spectral signal | Mean gain [95% interval] in S/cm | Better / tied / worse | Both found optimum | Both missed |
|---|---:|---:|---:|---:|
| Boundary, linked | +0.0000 [+0.0000, +0.0000] | 0 / 80 / 0 | 52 | 28 |
| Boundary, reassigned | -0.0123 [-0.0392, +0.0022] | 1 / 78 / 1 | 47 | 31 |
| Interior, linked | -0.0420 [-0.1251, +0.0000] | 0 / 78 / 2 | 49 | 29 |
| Interior, reassigned | -0.0039 [-0.0118, +0.0000] | 0 / 79 / 1 | 40 | 39 |
| No ridge | -0.0126 [-0.0367, +0.0000] | 0 / 78 / 2 | 44 | 34 |

All five 95% and 99% intervals included zero. The boundary-linked interval collapsed to zero because all 80 paired differences were zero. A bootstrap cannot produce an event that never appeared in its sample. **No equivalence margin was specified.**

Of the 393 ties, **232 reached a global optimum and 161 left room to improve**. The score counts the best latent value bought, even if the optimizer later recommended another site. There were 89 searches whose sequence diverged from composition alone. Of these, 35 returned to the same paid set by the end. The rule opened on 1,741 decisions. Only 165 of those decisions overrode the proposal composition alone made on the same history.

## The holdout predictions

Before the job, the [experimental designer](../records/gate5-design-1.json) recorded three directional predictions. Each family has 40 independent libraries and 80 matched starts. These assessments check the observed sign of a forecast, not statistical significance.

| Prediction | What occurred in round 5 | Assessment |
|---|---|---|
| The gate beats composition on the interior linked mean. | G−C was −0.0420 simulated S/cm. | Missed |
| The gate does no better on the interior reassigned mean. | G−C was −0.0039. | Direction matched |
| On the no-ridge control the gate makes fewer substantial losses than always using profiles. | G lost at least 1 against C on 0 of 80 starts. U did so on 2 of 80. | Observed count matched |

**Where the gate cost the most.** When the ridge was inside a phase and profiles aligned with the target signal, unconditional sharing gained 0.157 over composition. The gated version lost 0.042 against composition. The exploratory gated-minus-always difference was −0.199 with a paired 95% library interval of [−0.381, −0.055]. This finding motivates checking whether early decisions matter more than cumulative prediction accuracy. It does not isolate a causal effect of an individual switch.

In descriptive counts across the five families, the always-on model had 12 losses of at least one simulated S/cm against composition, as well as 12 gains that large. The confirmed gate avoided ten of those loss events and had zero gains that large. Two losses occurred in both models, with none exclusive to the gate. The [paired downside table](paired-harm.csv) resamples the two starts together within each family. Categories are paired by library and start.

**What this demonstrates about the factory.** V3 recognized an inactive gate, changed its threshold, tested a specific model component and challenged the timing. It carried forward the reviewed results and spent its last allocation on a repeat with fresh libraries. This is evidence of adaptive design and a completed research workflow. The best-site results leave the scientific benefit of this prediction rule unresolved.

To test the scientific question further, I would change the gate's criterion. A model can reduce average prediction error on purchased sites while making worse choices near the optimum. A future, separately budgeted study could score predictions about which of two paid candidates did better near the current maximum, using only forecasts committed before those readings were available. That proposal has not been tested.


## What was frozen

The researcher requested five adaptive computational tests. The work used the P5 synthetic amendment and contains zero measured outcomes. Each reviewed experiment compared four searches within identical libraries, starting sites and noise. V3 received a fixed problem, a bounded menu of methods and two existing literature summaries. The designer selected the configuration, made a forecast and explained the proposed next change. A separate plan reviewer had to accept it before an execution seal. The numerical policies made the individual site choices on Locust.

After each round, the frozen results analyst saw the registered question, prospective design and aggregate results. A second role reviewed its reasoning. The next designer received the reviewed conclusions, the settings, the mean primary difference, harm count, alignment comparison and rate of changed choices by family. Per-start histories were outside that handoff. The analyst and reviewer could request revisions to interpretations. A revision spent zero experimental attempts. Model weights and agent definitions remained locked.

Rounds 1–4 used disjoint discovery streams. The fifth designer had to select an exact earlier setting with the first four reviews in hand. Round 5 doubled the number of independent libraries per setting. The analyst's conclusion about the method cannot establish that another factory version or another optimizer would fare the same.

## The search rule

Each search starts with eight paid sites on a 231-site grid. It has 24 more purchases and can never revisit a site. The first property reading arrives after purchase. A profile is free on a paid site, released in a block after the first eight sites and then after each pair. No unpaid profile or future response can be used to make a choice.

| Code | What chooses the next site |
|---|---|
| C | A Gaussian process fitted to composition and paid property scores, ranked by predicted mean plus one posterior standard deviation. |
| U | The spectral model unconditionally. S shares information between the target and two profile components. J adds a bonus for phase-boundary uncertainty. |
| G | A rule that switches between composition and the selected spectral model. The forecasts and recommendations for both use the purchases of G itself. |
| D | The same rule as G, with profiles reassigned to other sites in the same release block. This control disrupts the site link, including spatial alignment. |

G and D initially buy the composition proposal. They save both predicted **property means** at the chosen site before the first reading arrives. At the next decision the two forecasts have a paired error measured on the same site. After the minimum number of forecasts the spectral proposal is used only when its mean loss is strictly below `(1 − margin) × composition loss` over the chosen history. Equality uses composition. Loss measures absolute error (MAE) or squared error (MSE). A phase bonus can change the ranking but never enters the prediction error. This test checks predictive performance on the policy’s purchases. Ranking the best remaining sites is a different prediction task.

The four searches have separate mutable state. A switch means the gate selected a different site from the choice that composition would have made on **that same history**. Once the histories differ, a gate that closes still acts on its prior purchases. The control D asks whether correct site linkage matters. It can also change the phase map and the future search trajectory.

## Outcome and uncertainty

Each setting has independent libraries, with two starts per library. The registered score is the highest true value among the 32 paid sites in G minus the corresponding value in C. A positive number means closer to the global maximum. The simulator knows the true values for scoring. A search sees noisy first readings only. Before scoring, each policy names its two highest first readings with ascending ID ties. The repeat at rank one independently scores the first recommendation. The better of two repeats can benefit from repeat noise. These are secondary outcomes.

Each contrast averages the two paired starts before resampling complete libraries 10,000 times. Both 95% and 99% intervals are reported by family. They describe library variation for these generators. The sequential discovery rounds were exploratory. No interval is used as an equivalence test. A loss of at least 1 simulated S/cm against composition is a descriptive downside check. Counting serious losses alone can hide newly introduced harm, so [paired event counts](paired-harm.csv) also show which matched searches experienced it under both policies or just one. Two starts of the same library share its scores, so start counts are descriptive.

**How the simulations vary.** Boundary and interior cases differ in where the performance ridge sits relative to a change in profiles. Linked cases reuse a varying spectral signal in the target. Reassigned cases permute that component while retaining the ridge. The null has a permuted signal and no ridge. These controls still allow accidental associations. The [public generator](../replication/generate.py) is reused with disjoint streams. For round n, zero-based library g within the entire round uses draw index `10000*n+g`. Starts and donor assignments derive from this index. Every draw counts. The two starts in the same library share the preassigned site readings.

## What happened at review

V3’s [first confirmation reviewer](../records/learn5-review-1.json) requested an execution audit. The [revised analysis](../records/learn5-analysis-2.json) held the confirmation judgment because aggregates could not establish the timing of candidate access. We preserved that review and its original packet. The follow-up used the sealed numerical records to answer the custody question.

- The role lock, plans, prior evidence, input scripts, returned outputs and [fifth seal](5/seal.json) matched their registered digests. The fifth policy settings matched round 3 exactly. Draw IDs, initialization streams, matching and purchase budgets checked out.
- [Archived forecasts](forecast-audit.json) matched independent reconstruction at the logged sites using earlier readings only. The audit checked 115,200 adaptive proposals and 86,400 pairs of forecasts, including 28,800 in confirmation. [Endpoint checks](audit.py) recovered every nomination and the reported intervals from library-level records. These software checks establish reproducibility within the logged workflow. They cannot establish an independently witnessed timestamp or human blindness.
- After receiving [the audit packet](clearance.json), [v3’s analyst](../records/clearance-analysis-1.json) released the conditional findings and the [independent reviewer](../records/clearance-review-1.json) accepted the updated interpretation. All five calculations used original runs. A timeout while revising the fourth analysis was retried on the same evidence. Neither the retry nor the custody review initiated a new search.

## Traceability

- [Budget and frozen files](campaign.json) · [v3 handoffs](../gates_stage.py) · [policy code](worker.py) · [harness](stage.py) · [all five reviewed rounds](rounds.md). The registered gate choices are stored in each trial’s seal. Advisory handoffs change only after the preceding analysis clears review.
- [All primary comparisons and secondary measures](by-family.csv) · [full action histories by round](rounds.md) · [offline audit](audit.py) · [decision counts](decisions.py) · [paired downside](harm.py) · [verified MLflow summaries](track.py). Decision and paired-harm diagnostics were computed separately from sealed histories. They are descriptive additions. A lower-error comparison without a margin counts a potential opening on the realized path. It does not resimulate subsequent decisions.
- Run `python verify.py` and `python gated/audit.py` from the project root with NumPy. The first verifies the role records. The second verifies custody, campaign costs, matched starts, releases, decisions, nominees, scores and library bootstrap intervals. The factory installation can reconstruct all the private receipts offline with `python verify.py --receipts`.
- To reproduce a single numerical job in an empty directory, copy the immutable script and inputs listed in that round’s seal with their original basenames, together with the seal itself. The manifest gives their exact hashes. Use the registered one-core environment and run `python worker.py` with the original NumPy version. The search outputs are synthetic. Job credentials and provider caches stay outside the repository.

Run `python gated/forecasts.py` and `python gated/custody.py` for the additional numerical checks requested by the reviewer. Use one BLAS thread for the numerical audit. These scripts use recorded study inputs only. The MLflow receipts in each numbered directory link the reported aggregate scores to tracking runs. Each run contains 835 numerical metrics.
