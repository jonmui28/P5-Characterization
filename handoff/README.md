# CAMEO with the published handoff rule

**The adapted CAMEO policy found better oxide resistance on average than composition alone. On the hydrogen-evolution library the composition policy found higher activity. For locating the exact best recorded site, P5's simpler diffraction bonus led on both spreads.**

This report covers the closer transfer of the authors’ simulation. The [initial experiment](../cameo/README.md) and its unfavorable outcomes remain available. An audit of the authors' MATLAB simulation identified two details that affect how the method spends its budget. We used a separate prospective [reviewed design](../records/hplan-design-1.json) for the correction. The previous results were known. Both experiments are retrospective.

## What counted as success

Each method starts with the same eight sites and buys 24 more. We repeat this on 20 matched starts for each spread. The primary outcome is the best valid paid archive score after 32 attempts. We also count how often the search finds the strongest eligible public record. A missing result consumes a choice. XRD profiles cost zero on paid sites. The policies receive the first eight together and later profiles in pairs. The 40 additional Locust searches used 1,280 retrospective choices. Historical comparisons were verified and reused at zero new cost.

| Search | La–Co–Ni–O mean best R ↓ | Best site | Ir–Pd–Pt–Rh–Ru mean best activity magnitude ↑ | Best site |
|---|---:|---:|---:|---:|
| CAMEO, persistent switch | 237.76 | 8/20 | 3.77821 | 8/20 |
| First transfer, repeated stability check | 248.48 | 6/20 | 3.76013 | 7/20 |
| P5 composition UCB | 296.57 | 12/20 | 3.81003 | 9/20 |
| P5 XRD boundary bonus | 269.60 | 14/20 | 3.81468 | 13/20 |
| P5 shared model + boundary bonus | 262.99 | 14/20 | 3.81226 | 12/20 |

Native values are arithmetic means of the recorded best site on each search. Oxide resistance retains instrument units. The alloy table shows the absolute published cathodic response at the reported potential, using the release convention. The data preserve signed responses. The C, B and J arms are the [previous P5 archive controls](../measured/README.md).

The highest released score corresponds to resistance 232.3572 on the oxide and a response magnitude of 3.817864522 on the alloy. This defines success over available records only. **Scaled** in the new lock means the sole registered starting-range transfer for this allocation. The worker uses the scaled scores and writes the commitment state. In the joined results, `latched` means that corrected scaled path. The label `scaled` in the same table refers to the prior matched control, which rechecked stability. All paired outcomes use the original objectives.

## Matched effects

Here positive means the persistent method found a better recorded property. Intervals resample the same 20 paired initial sets 10,000 times within one spread. They measure start variation. Twenty searches on one recorded spread provide limited information about transfer to other experiments. Score differences and hits are distinct endpoints.

| Spread | Persistent minus | Mean score difference | Paired 95% interval | Wins / ties / losses |
|---|---|---:|---:|---:|
| La-Co-Ni-O | C | +0.165946 | [+0.027796, +0.311694] | 7 / 5 / 8 |
| La-Co-Ni-O | B | +0.089086 | [-0.017097, +0.200968] | 4 / 7 / 9 |
| La-Co-Ni-O | J | +0.072660 | [-0.017097, +0.180743] | 4 / 7 / 9 |
| La-Co-Ni-O | scaled | +0.037937 | [+0.001900, +0.089145] | 5 / 14 / 1 |
| Ir-Pd-Pt-Rh-Ru | C | -0.031818 | [-0.053258, -0.013213] | 5 / 4 / 11 |
| Ir-Pd-Pt-Rh-Ru | B | -0.036472 | [-0.057902, -0.017193] | 3 / 6 / 11 |
| Ir-Pd-Pt-Rh-Ru | J | -0.034055 | [-0.056750, -0.013250] | 4 / 5 / 11 |
| Ir-Pd-Pt-Rh-Ru | scaled | +0.018080 | [-0.002696, +0.041485] | 8 / 7 / 5 |

**Oxide.** The primary score is −ln(R). Against C, the geometric mean ratio of best resistances was 0.8471. That corresponds to 15.3% lower resistance, with a paired interval from 2.7% to 26.8% lower. CAMEO won seven starts and lost eight. The five ties put the median paired difference at zero. Larger wins explain the better mean. On the same sites, rescoring by the median of the probe records gave a log-score advantage of +0.16534. The hit analysis concerns only the registered first-record objective.

**Hydrogen evolution.** The activity-magnitude change versus C was -0.031818, or -0.84% relative to C's mean best. Its paired interval stayed below zero. At 16 attempts C averaged 3.79231, ahead of the corrected policy's 32-site mean. That checkpoint is descriptive.

**Exact hits.** On the oxide four starts reached the released minimum with both policies, four with CAMEO alone, eight with C alone and four with neither. On the alloy the corresponding counts were three, five, six and six. The 95% paired intervals for the differences in hit rates contain zero on both archives. [Paired diagnostics](diagnostics.json)

## Why the timing mattered

The initial adaptation checked for a stable map at every decision. It returned to mapping after starting optimization in 17 of 20 oxide searches and 18 of 20 alloy searches. The public simulation sets its optimization flag once and uses an acquisition clock for optimization.

The corrected search uses the same initial score scaling and the same composition graph and paid profiles. It compares the current predicted map with the map four adaptive decisions earlier. At the first eligible Fowlkes–Mallows index of 0.8 or greater it stays in property search, while updating the map. The first possible GP choice is purchase 14. The optimization counter starts at one and advances on GP purchases. A failed region fit can trigger composition-distance sampling. The saved histories check that no charged adaptive decision reverted to phase mapping after commitment.

| Spread | Original GP choices of 24 | Persistent GP choices of 24 | Starts using GP | Mean first GP choice when reached |
|---|---:|---:|---:|---:|
| La-Co-Ni-O | 8.50 | 14.70 | 19/20 | 17.53 |
| Ir-Pd-Pt-Rh-Ru | 8.05 | 13.95 | 20/20 | 19.05 |

Every mapping decision can itself find a high-performing composition. This comparison changes the switch and the exploration clock together. The score improvement over the initial transfer is consistent with a cost to repeated mapping, but the design cannot separate the two changes. One oxide start never entered property search. There is no independent validation of the inferred phase identities.

## What carries over from the original study

We followed the [paper](https://doi.org/10.1038/s41467-020-19597-w) and [authors' released simulation and transfer settings](../cameo/transfer.md). Spectral clustering, graph cuts and fitted mixtures map purchased diffraction. A harmonic graph model propagates labels and chooses a point to reduce expected misclassification. Stable maps lead to a regional Gaussian process, upper confidence acquisition and a penalty for depth inside the region. See [the exact source comparison](reference.json) and [the locked implementation](worker.py).

The article's materials, property, initial information and instrumentation differ. Here profiles arrive in paid pairs, coefficients use composition fractions, GP fitting is in Python, and a radial edge estimate replaces the original Voronoi operation. The transfer uses a three-profile reconstruction approximation for endmembers. It has no phase prior, expert input or modified optimum. We used eight starts and retained measured resistance and published activity. The Fe–Ga–Pd peak enhancement and benchmark task were excluded. This is an implementation transfer on other materials. It cannot estimate the paper's speedup or the exact MATLAB policy's performance.

The [release inventory](../library-screen/README.md) documents attribution, versions and joins for the two CC BY releases. The oxide search screens invalid metal fractions, charges nonpositive first resistance records as failures and uses no companion deposition endpoints. The alloy search relies on the authors' measurement-area correspondence across library copies. Both Ag archives remain held. Missing records may conceal superior sites. No new film or lab measurements were made.

## Interpretation and independent review

[Initial v3 interpretation](../records/hscore-analysis-1.json) · [independent critique](../records/hscore-review-1.json) · [paired hit deltas](diagnostics.json)

The descriptive lead over the earlier recurrent switch was positive on both systems. The composition-only benchmark changed the interpretation on the alloy. Evaluating a warm-start gain, a mean endpoint and an exact optimum are three distinct questions. This experiment registered the mean best endpoint as primary. The 20 starts do not give 20 independent wafer replicas.

## Checks and reproduction

[Scope](brief.json) · [independent approval](../records/hplan-review-1.json) · [custody](../records/clift-review-1.json) · [lock](lock.json) · [worker receipt](receipt.json) · [40 histories](paths.json) · [200 arm / start rows](comparison.csv) · [matched scores](report.json) · [review packet](packet.json) · [MLflow receipts](tracking.json)

The custodian reconciled ordered starts, costs, keys, masks and comparator scores with the prior receipts. An evaluator assertion initially counted only the new traces in a dictionary also containing the two policies' matched histories. The check now requires 20 new and 20 old logs per spread. No policy choices were repeated. After closure, the [evaluator](grade.py) checked the switch from the logged history and rebuilt outcomes from public archive data. A separate [offline audit](audit.py) checked signatures and independently recalculated all 30 intervals from the public results CSV. V3 interpretation uses the released comparison packet.

Rebuild using the [ingestion steps](../measured/README.md). The corrected custody stage also needs the previous public replay receipts. With the locked inputs, [stage.py](stage.py) prepares the recorded [registration](registration.json). Run the registered numerical job on Locust with its recorded environment. grade.py uses the original execution directory and receipt. For public checks run audit.py directly from this folder. The trajectories encode zero-based retained positions. The CSV reports registered site identities for the best values.

[La-Co-Ni-O on MLflow](https://mlflow1.muicraft.com/#/experiments/44/runs/1397f880ae9540108308bc36224b2b5f)

[Ir-Pd-Pt-Rh-Ru on MLflow](https://mlflow1.muicraft.com/#/experiments/44/runs/ef1868497f36473d908cd45759b99c64)

The [archived worker settings](../cameo/transfer.md) and [earlier study history](../cameo/README.md) document the approximations. The independent v3 reviewer accepted this limited comparison. See [the verification code](../verify.py) for the locked study receipts.
