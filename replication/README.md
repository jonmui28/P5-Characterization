# Does diffraction help when the simulated libraries change?

**At 32 purchases, adding diffraction to composition gave no clear improvement in any of the five settings.** The largest average improvement appeared on a test where the spectral signal had been reassigned. On the interior peak with a linked signal, the simpler policy with the same boundary bonus and variance adjustment edged out the full joint model by 0.031 simulated S/cm. This comparison was exploratory.

The [v3 analyst](../records/transfer-analysis-1.json) and [independent reviewer](../records/transfer-review-1.json) agreed that the results leave both superiority and equivalence unresolved. The study measures a search policy on synthetic data. It supplies no measured conductivity results or comparison between factory versions.

## Performance across libraries

V3 ran 3,600 searches across **200 independent synthetic libraries**, with 40 per setting, two matched starts per library and nine policies. All policies started with the same eight sites in each matched search. Each then made 24 sequential choices on its own history of paid results. Each distinct formulation cost one composition unit. Characterization of a paid sample cost zero extra units.

The primary result measures the **best true value among the 32 purchased compositions**. J is the combined boundary and shared prediction policy. C uses only composition and paid property readings. A positive difference means J got closer to the best available composition. All differences below are simulated S/cm.

| Peak and signal | J minus C | 95% interval | 99% interval | Better / tied / worse | Gain ≥1 / loss ≥1 |
|---|---:|---:|---:|---:|---:|
| Boundary, linked | +0.013 | [-0.207, 0.224] | [-0.284, 0.293] | 6 / 69 / 5 | 4 / 2 |
| Boundary, reassigned | -0.071 | [-0.276, 0.096] | [-0.345, 0.137] | 19 / 46 / 15 | 2 / 4 |
| Interior, linked | +0.099 | [-0.222, 0.438] | [-0.317, 0.539] | 11 / 58 / 11 | 7 / 4 |
| Interior, reassigned | +0.130 | [-0.135, 0.429] | [-0.217, 0.553] | 14 / 48 / 18 | 5 / 4 |
| No ridge, reassigned | +0.000 | [-0.012, 0.014] | [-0.015, 0.018] | 4 / 71 / 5 | 0 / 0 |

The two starts share their library, spectra and noise. The analysis averages both paired differences within each library, then weights the 40 libraries equally. Intervals use 10,000 paired bootstrap resamples of whole libraries per setting. The five 99% intervals give a conservative simultaneous assessment under nominal bootstrap coverage. No pooled decision rule was registered. A difference of 1 is a preselected diagnostic for substantial harm or gain. It is a simulation convention.

## What the ties mean

| Setting | Ties | Both found optimum | Already in starts | Both missed | Missed by >1 | Largest remaining gap |
|---|---:|---:|---:|---:|---:|---:|
| Boundary, linked | 69 | 64 | 5 | 5 | 2 | 4.066 |
| Boundary, reassigned | 46 | 29 | 3 | 17 | 1 | 5.283 |
| Interior, linked | 58 | 51 | 2 | 7 | 6 | 4.717 |
| Interior, reassigned | 48 | 39 | 2 | 9 | 4 | 5.146 |
| No ridge, reassigned | 71 | 71 | 42 | 0 | 0 | 0.000 |

Of the 292 tied searches, 254 reached the global maximum and 38 left room to improve. Of the 254 successful ties, 54 already contained an optimum among the eight starting compositions. In the remaining 200, both policies acquired an optimum later. The last column measures how far the best purchased value was from the global maximum when tied. The null has multiple global maximizers and often starts with one. It is an easy control for this search budget.

The sharpest downside was a loss of 5.784 simulated S/cm with a boundary peak and linked spectra. The small average difference in that setting masks the occasional cost of a bad search. A positive mean can also coexist with fewer wins than losses. In the interior reassigned setting, J won 14 and lost 18, but its wins were larger on average.

## Which part changed the result?

Each new control makes all 32 purchases from its own history. R retains the estimated variance of the target but zeroes the target-to-spectrum covariances. RB adds exactly the boundary bonus used by B on the same history. J adds cross-channel prediction. Each policy updates after every purchase, with characterization released after the starts and then in pairs. This design compares full searches, so individual trajectories may diverge.

| Setting | Boundary B−C | Variance RB−B | Covariance J−RB | S−R with no bonus | J−C |
|---|---:|---:|---:|---:|---:|
| Boundary, linked | -0.035 | +0.048 | +0.000 | -0.002 | +0.013 |
| Boundary, reassigned | -0.000 | -0.117 | +0.046 | +0.063 | -0.071 |
| Interior, linked | +0.028 | +0.101 | -0.031 | -0.098 | +0.099 |
| Interior, reassigned | +0.113 | +0.014 | +0.003 | +0.032 | +0.130 |
| No ridge, reassigned | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |

Values are exploratory mean differences in the best purchased latent score. The first three sum to J−C up to rounding. Additional controls use profiles shifted among paid compositions in each release. Those shifts disturb both site identity and spatial information. In the reassigned libraries the target ridge can still depend on the phase offset. The controls distinguish several possible explanations without isolating a causal effect in measured materials.

**Inside a phase, with a linked signal**, J gained about 0.099 versus C. Keeping the variance adjustment and boundary bonus while switching off property–spectrum covariance produced a gain of about 0.130 versus C. Adding covariance reduced that gain by about 0.031. **Inside a phase, with the signal reassigned**, boundary weighting alone accounted for about 0.113 of the observed 0.130. These comparisons do not support an advantage from sharing the spectral scores specifically. Intervals and individual paired outcomes are available in [the contrasts](paired.csv).

## Finding versus recommending

An optimizer can visit the best candidate and still nominate another one after a noisy first reading. The scorer alone sees the latent values on all 231 sites. Both nominees were sealed by ranking the 32 paid first readings, with lower site ID breaking ties. The first-ranked repeat tests that recommendation. The historical best of two repeats selects on repeat noise.

| Setting | C found / named | J found / named | First nominee repeat J−C | Best of two repeats J−C |
|---|---:|---:|---:|---:|
| Boundary, linked | 67 / 49 | 68 / 48 | +0.024 | +0.030 |
| Boundary, reassigned | 37 / 27 | 43 / 36 | -0.084 | -0.108 |
| Interior, linked | 58 / 45 | 57 / 46 | +0.103 | +0.073 |
| Interior, reassigned | 53 / 37 | 46 / 31 | +0.133 | +0.123 |
| No ridge, reassigned | 76 / 63 | 75 / 58 | -0.028 | -0.030 |

Counts are out of 80 matched starts per setting. “Found” means paid for a global maximizer. “Named” means recommended one at rank one. The latent optimum can have several maximizers. The generator preassigns site noise and one independent repeat per site. The same site returns the same reading to every policy in that library.

## What to test next

A follow-up could target the risk of losing a useful candidate when a structural model changes the next choice. Compare the locked composition baseline with a policy that uses characterization only when it makes a better out-of-sample prediction on already purchased sites. Register the gate and thresholds on separate simulations, then test fresh libraries. To make a materials claim, a separately cleared public measured library must establish the site mapping, conditions, purchase cost and timed profile availability.

## Design, custody and reproducibility

- [Prompt](brief.json) · [historical scoring record](precedent.json) · [reviewed amendment](../records/amend-design-1.json) · [independent approval](../records/amend-review-1.json). The first three reviews requested a definitive historical endpoint. The amendment supplied the archived scoring code and clarified profile release to all eight characterization arms. All roles used the same lock. V3 designed and interpreted the study. The nine frozen algorithms selected sites using their own measurements.
- [Registration](registration.json) · [execution seal](seal.json) · [generator](generate.py) · [search](worker.py). Each of five settings uses 40 independent ridge, spectral and noise draws on the same 231-composition grid. The generator shifts and bends a transition and changes the ridge height and width. The linked version uses a spectral peak shift in the score. The reassigned version permutes that component. The null removes the ridge. Noise SDs are 0.02 per spectral channel and 0.2 for each property reading. All inputs are generated.
- [Search outputs](sealed/libraries.json) · [custody](custody.json) · [scoring addenda](scoring.json) · [import correction](rescore.json). Search ran once on Locust. Before scoring, the oriented keys for five pair contrasts were reconciled with the registered evidence query. The first scoring job stopped at library zero on a missing fingerprint import. The fixed [entry point](orient.py) supplies that import and the registered orientations to the original [scorer](score.py). No search was repeated. Local rescoring of the sealed records reproduced all four returned score files byte for byte.
- [3,600 purchased sets and endpoint scores](runs.csv) · [45 strategy summaries](arms.csv) · [180 paired comparisons](paired.csv) · [agent evidence](evidence.json) · [MLflow readback](tracking.json). The budget was 115,200 simulated composition attempts, 102,400 paid-site profile releases and 7,200 post-search readings.
- [Sealed histories and scoring arrays](sealed/) include only synthetic values. Run `python replication/check.py` from the repository root with NumPy for an offline audit. To reproduce scoring in a clean temporary directory, copy the script and inputs named in [the scoring job](rescore.json) by basename from this folder, its sealed subfolder, the project root and the pricing folder. Run `python orient.py` there. To replay the job itself, `python replication/stage.py` checks and stages the registered package under the local study folder. Use an approved Locust profile. [Offline handoff audit](../verify.py) verifies the role records.
