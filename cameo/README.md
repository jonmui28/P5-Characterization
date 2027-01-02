# How did the CAMEO search strategy perform at 32 sites?

**Implementation update.** This is the initial, recurrent stability check. The [published-switch comparison](../handoff/README.md) tracks the reference's persistent transition more closely and supersedes this version as the lead CAMEO comparison. The initial result remains a paired sensitivity control. Both reports retain the eight-site paid-data setup of P5.


**The outcome depended on the property and on the goal.** On the oxide a few large improvements raised the average, but CAMEO found the best released site half as often as composition alone. On the alloy both the average and the hit frequency favored composition alone. The earlier P5 boundary policy found the best site more often on both spreads.

This is a paired transfer of the search workflow. Each spread contributes twenty starting sets. The same eight initial compositions precede 24 sequential purchases. Each attempted composition costs one, even if the measurement failed. Composition is visible across the roster. Properties arrive at purchase. Paid XRD profiles arrive after the initial eight and in pairs thereafter. The highest score from any of the 32 sites counts. Each search starts over. V3 designed and reviewed the comparison and interpreted its outcome. The Python policies chose sites.

## Average best property and chance of finding the archive maximum

Each cell gives the mean of 20 best recorded values, followed by the number of searches reaching the best available site. Oxide resistance is in archive units, lower is better. For the alloy we show the magnitude of cathodic current density at the reported potential, higher is better. The original signed values remain in the CSV.

| Search method | La-Co-Ni-O | Ir-Pd-Pt-Rh-Ru |
|---|---:|---:|
| CAMEO transfer, start-scaled | 248.47616 · 6/20 | 3.76013 · 7/20 |
| CAMEO transfer, native score | 248.92605 · 5/20 | 3.76013 · 7/20 |
| C · composition UCB | 296.56545 · 12/20 | 3.81003 · 9/20 |
| B · XRD boundary bonus | 269.59541 · 14/20 | 3.81468 · 13/20 |
| J · shared GP plus boundary bonus | 262.99270 · 14/20 | 3.81226 · 12/20 |

The historical C, B and J controls come from the [original replay](../measured/README.md). Their results were known when this comparison was planned. The replay verified all 120 comparator histories, endpoint scores, site indexing and matched starts against their locked archives. The new allocation covered 80 runs and 2,560 charged selections on Locust. These counts include repeated access across trajectories. No new material was made.

## Matched outcomes after all 32 attempts

Positive values favor the first arm. W / T / L counts terminal score wins, ties and losses. The planned primary comparison within each spread is **scaled minus C**. Each 95% interval uses 10,000 resamples of the 20 paired starts. These describe start sensitivity on the observed spreads. No pooled claim or adjustment for multiple contrasts.

| Spread | Difference | Paired mean | 95% interval | W / T / L |
|---|---|---:|---:|---:|
| La-Co-Ni-O | scaled-C | +0.128008 | [-0.017740, +0.286654] | 6 / 5 / 9 |
| La-Co-Ni-O | scaled-B | +0.051148 | [-0.065176, +0.183899] | 5 / 4 / 11 |
| La-Co-Ni-O | scaled-J | +0.034723 | [-0.070204, +0.154175] | 5 / 4 / 11 |
| La-Co-Ni-O | native-C | +0.126109 | [-0.021540, +0.282855] | 5 / 7 / 8 |
| La-Co-Ni-O | scaled-native | +0.001900 | [-0.049308, +0.051207] | 2 / 17 / 1 |
| Ir-Pd-Pt-Rh-Ru | scaled-C | -0.049898 | [-0.078045, -0.024513] | 5 / 2 / 13 |
| Ir-Pd-Pt-Rh-Ru | scaled-B | -0.054552 | [-0.082535, -0.029126] | 3 / 4 / 13 |
| Ir-Pd-Pt-Rh-Ru | scaled-J | -0.052135 | [-0.081568, -0.025049] | 4 / 3 / 13 |
| Ir-Pd-Pt-Rh-Ru | native-C | -0.049898 | [-0.078045, -0.024513] | 5 / 2 / 13 |
| Ir-Pd-Pt-Rh-Ru | scaled-native | +0.000000 | [+0.000000, +0.000000] | 0 / 20 / 0 |

**Oxide.** The registered search score is −ln(R). The mean log-score advantage gives a geometric mean ratio of 0.8798 for the best resistance. The corresponding ratio interval is [0.7508, 1.0179]. The median-of-repeat readings on the same purchased sets gave +0.12706 in log units. Several large improvements outweighed more frequent small losses. The archive minimum was obtainable in one of the eight-site initial sets. Nonpositive first records remained charged misses. The result concerns the reported probe resistance on the joined oxide sample. The electrochemical channel on a different spread was excluded.

**Alloy.** The registered score negates the archived cathodic record. Relative to C’s mean best activity magnitude, the scaled shortfall was 1.31%. At 16 purchases C already averaged 3.79231, ahead of CAMEO at 32. This is a descriptive checkpoint. The primary comparison uses all 32 purchases. Both variants yielded the same terminal best on every alloy start. The activity endpoint is the released common-grid average. The diffraction and activity records use corresponding registered areas on wafer copies, subject to the limits of the [custody review](../records/clift-analysis-1.json).

### Did the two policies hit the same maximum?

The [paired hit audit](paired-hits.json) uses one indicator per saved search. Each pair is counted once. The intervals are exploratory paired whole-start bootstrap intervals for CAMEO hit frequency minus composition hit frequency. Both endpoints use the highest **released** score on the retained roster. Missing labels could conceal a better site.

| Library | Both hit | Scaled only | C only | Neither | Difference in hit rate, 95% interval |
|---|---:|---:|---:|---:|---:|
| La–Co–Ni–O | 4 | 2 | 8 | 6 | −30 pp [−60, 0] |
| Ir–Pd–Pt–Rh–Ru | 2 | 5 | 7 | 6 | −10 pp [−45, 25] |

The oxide median sensitivity covered the paid-set scores only. The hit table uses the first recorded value, and the frequency under a different optimum definition remains open.

## How the search spent its budget

| Library | Mean mapping choices | Mean property GP choices | Starts reaching GP | First GP purchase, conditional mean | Missing endpoints per path |
|---|---:|---:|---:|---:|---:|
| La-Co-Ni-O | 15.50 | 8.50 | 19/20 | 17.53 | 4.60 |
| Ir-Pd-Pt-Rh-Ru | 15.95 | 8.05 | 20/20 | 19.05 | 0.15 |

Mapping also reveals a property and can find the optimum. These stage counts indicate a plausible budget tradeoff. The test did not separately vary time spent mapping, phase estimation or the property model. It cannot assign a causal share of the result to any one of them.

## Comparison with the publication

The public simulation first learns regions from diffraction and propagates their labels over a composition graph. It chooses the next mapping measurement by minimizing the expected number of classification errors. Once the inferred map is stable it ranks regions by their best GP predictions and favors high upper-confidence scores near the selected region’s edge. The transfer follows the published 0.8 stability rule at four-decision lag, single-region search and edge weight of 10. At each decision it can resume mapping. A fixed score scale and a separate native-score sensitivity test address the units of that edge term.

The [article](https://doi.org/10.1038/s41467-020-19597-w) and [source settings and substitutions](transfer.md) describe the reference and the transfer. We reused eight matched starts, a known metal-composition roster and existing paid XRD. We used approximate endmember fitting and graph cuts, a neighbor graph in composition space, a radial boundary approximation and Python GP fitting. There is no system-specific phase prior, expert intervention or enhancement of the archived maximum. C is the P5 comparator. The original Fe–Ga–Pd benchmark used a different objective with a modified peak. These experiments cannot validate its reported acceleration or establish phase accuracy.

Two silver-containing spreads retained their existing registration holds. The measured maxima are the best eligible readings present in these archives. Missing records and copy correspondence limit inference. Neither archive provides an independent physical confirmation.

## Study files

[Protocol](brief.json) · [reviewed design](../records/cmap-design-2.json) · [review](../records/cmap-review-2.json) · [alignment checks](checks.json) · [lock](lock.json) · [Locust receipt](receipt.json) · [implementation](worker.py) · [200 arm-by-start records](comparison.csv) · [all paired effects](report.json) · [purchase logs](paths.json) · [tracking](tracking.json)

**Audit scope.** The v3 interpretation and independent reviewer received the release summary and paired outcomes. The separate custodian verified controls and reconstructed their archive scores. The [offline audit](audit.py) checks release digests and recomputes all 30 score intervals directly from the table. The [initial hold](../records/ccheck-analysis-1.json) and [follow-up clearance](../records/clift-review-1.json) document why the transfer required additional checks. Eligibility applies only to the recorded endpoints. Offline checks cannot establish physical equivalence of the alloy copies or unmeasured properties.

The [public data inventory](../library-screen/README.md) links both CC BY 4.0 releases and their authors. Transformations include composition screening, paid profile normalization, conditional record conversion and matching by registered site. Rebuild following the [earlier ingestion instructions](../measured/README.md). Check the array hashes with stage.validate. Reproduce the exact isolated worker inputs using [the registration](registration.json) and [the local staging tool](stage.py). Execute the worker once with the recorded NumPy and SciPy versions and one BLAS thread. [The evaluator](grade.py) requires a matching Locust receipt. Public purchase indices are zero based, into the retained registered roster.

[La-Co-Ni-O on hosted MLflow](https://mlflow1.muicraft.com/#/experiments/44/runs/2289095107c64272b92105ad199ee376)

[Ir-Pd-Pt-Rh-Ru on hosted MLflow](https://mlflow1.muicraft.com/#/experiments/44/runs/31de835968cf4e8089b352c68341da35)

[Results review 1](../records/cscore-review-1.json) · [revised analysis](../records/cscore-analysis-2.json) · [accepted analysis review](../records/cscore-review-2.json)
