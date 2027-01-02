# Does XRD help find better materials within 32 attempts?

**The joint search improved the oxide result on average. The alloy result is inconclusive.** A simpler policy using only the diffraction boundary bonus matched the joint method in 19 of 20 starts on each library. On the oxide their one difference favored the joint method. On the alloy it favored the boundary method.

This is a retrospective search of two public thin-film libraries. A purchase reveals an existing record. It represents a hypothetical synthesis cost. No new specimens were made. The analyst and reviewer worked with locked v3 definitions. The numerical optimizer updated its estimates after each purchase. V3 did not rewrite the policies between starts.

**Execution.** Two libraries × 20 matched starts × eight policies × 32 purchases yielded 320 trajectories. These include 2,560 start purchases and 7,680 adaptive purchases. Every purchase on the seven structure-using arms included a profile, giving 8,960 profile releases across policies. The same experimental observations recur across starts and arms. The accounting totals are replay counts.

## Registered primary comparison

Twenty paired starts per library. Each comparison uses the best valid property paid for by choice 32, including the eight common starts. C sees metal fractions. J also uses XRD to estimate phase boundaries and to model the property jointly with structural features.

| Library | C found best | J found best | J wins / ties / losses | Mean J minus C score [95% interval] |
|---|---:|---:|---:|---:|
| La-Co-Ni-O | 12/20 | 14/20 | 5 / 13 / 2 | +0.093285 [+0.001900, +0.211238] |
| Ir-Pd-Pt-Rh-Ru | 9/20 | 12/20 | 6 / 11 / 3 | +0.002237 [-0.005743, +0.010780] |

**Oxide.** The geometric mean of the paired resistance ratios was 0.9109, or 8.9% lower resistance for J. The paired interval translates to 0.19% to 19.04% lower. The score is −ln(R) using the same archive unit throughout. Ten ties reached the observed best and three were below it. Scoring the same paid sets using the 30-reading median gave a mean score difference of +0.09313. That check reuses the original selections.

**Alloy.** The average increase in magnitude of cathodic current density was 0.002237 in the publication's A/cm² convention, about 0.059% of C’s mean best magnitude. The interval includes zero. Six ties reached the observed maximum and five fell below. The largest single advantage was 0.065802. Omitting that pair changes the mean difference to -0.001108. This is a post hoc sensitivity check. The primary estimate includes all pairs.

The intervals use 10,000 within-library resamples of entire matched starts. They describe sensitivity to initial sites on one fixed spread. The materials-level sample size is two. All 28 contrasts per library are available in the results. Only J minus C was primary. No pooled score, multiplicity adjustment or significance gate was used.

### Available archive maxima

| Spread | Source site | Recorded property | Among the eight starts |
|---|---:|---:|---:|
| La-Co-Ni-O | 71 | 232.3572 | 1/20 |
| Ir-Pd-Pt-Rh-Ru | 324 | -3.817864522 | 0/20 |

The identifiers use the registered zero-based archive position for oxide and one-based measurement area for HER. Both libraries have one best eligible published value. Blank or unusable records can hide better sites. These values are upper bounds on attainable scores within the scored roster only.

## What caused the differences?

B adds a bonus for uncertainty near an inferred diffraction boundary to the composition model. S uses a property model informed by paid diffraction features. J uses both. Shifted controls reassign the same paid diffraction profiles within each release block. G chooses S only when it has lower mean absolute prediction error on at least six prior valid adaptive purchases. A switch in selection rule can still return the same site.

| Policy | Oxide mean best score | Oxide best hits | Alloy mean best score | Alloy best hits |
|---|---:|---:|---:|---:|
| C | -5.63702 | 12 | 3.810028 | 9 |
| B | -5.56016 | 14 | 3.814682 | 13 |
| S | -5.82163 | 12 | 3.808571 | 8 |
| J | -5.54373 | 14 | 3.812265 | 12 |
| G | -5.69713 | 13 | 3.812409 | 8 |
| B_shift | -5.58103 | 12 | 3.798992 | 6 |
| S_shift | -5.79928 | 11 | 3.808099 | 7 |
| J_shift | -5.61415 | 12 | 3.793970 | 5 |

J beat the misaligned profile control on average in both libraries. Only the alloy comparison clearly separated them across starts. A poor shuffled model can exaggerate the impression of an advantage. Composition alone is the more practical benchmark. G switched between the composition and shared decision rules on 16 oxide starts and 19 alloy starts. It enabled the shared rule on 161 of 480 oxide decisions and 260 of 480 alloy decisions. The two rules often recommended the same site. G actually departed from its own composition recommendation 34 times on the oxide and 59 times on the alloy. Its oxide mean best score fell below C, while the alloy mean narrowly increased. Forecast errors were measured at sites each arm chose. Different arms can see very different forecast tasks.

[Every paired contrast](pairs.csv) includes the native difference, same-purchase sensitivity score and whether a tie reached the observed maximum. For the oxide, start 14 contributed a log difference of +0.82931 for J relative to C. Even omitting that pair, the mean would be +0.05455. The single J advantage over B came from start 19. On the alloy, S trailed C and J trailed B in the mean, meeting the registered rule to reconsider shared modeling. Both signs depend on start 19. Removing it produces a positive average S minus C and a tie between J and B. These are descriptive checks of individual starts, with all starts retained for scoring.

## What the agents could use

- The optimizer knew the candidate composition roster. Each matched start used the same eight sites across policies. It then picked 24 sites sequentially. A failed label consumed a site. Composition cost one, with any associated property and diffraction readings included. Structure-aware policies received their initial profiles after purchase eight and subsequent profiles in paid pairs. No profile of a candidate under consideration was released before purchase.
- **La–Co–Ni–O** used the registered position on the oxide spread. The chemistry screen retained 331 of 342 sites. The first archived resistance was positive at 272. The other 59 remained charged failures if selected. The resistance objective concerns instrument readings. Geometry, film thickness and oxygen stoichiometry limit any claim about intrinsic conductivity. The electrochemical records from the other deposition were excluded.
- **Ir–Pd–Pt–Rh–Ru** used 342 positions and 338 released HER labels. The score negates the published signed mean at −0.2 V versus RHE. Four missing values stayed hidden until purchase. This compares reported site averages across indexed copies. The native table gives a potential and the publication supplies the current-density convention. No independent verification of absolute calibration or repeat performance was possible.
- **Ag–Au–Cu–Pd–Pt and Ag–Au–Pd–Pt–Ru** were held out by the evidence review. Matching composition names and position numbers alone could not establish correspondence between copies used for diffraction and activity. Both 5,120-choice allocations expired unused.

## V3 interpretation and review

[Analyst version 1](../records/real4-analysis-1.json) · [independent review 1](../records/real4-review-1.json)

[Analyst version 2](../records/real4-analysis-2.json) · [independent review 2](../records/real4-review-2.json)

The first reviewer requested individual-start contrasts and a clearer account of sensitivity checks. Two revision calls reached the 300-second local time limit. The supervisor allowed up to 900 seconds on the same role request. Instructions, models, data, completed searches and scoring stayed locked. The agents received [the aggregate evidence packet](evidence.json). They had no access to worker logs or per-site profiles. The analyst saw the first-record pairs and aggregate median sensitivity. The full sensitivity pairs in this report come from the trajectories after the search. This is an offline verification of the recorded output. No search was repeated.

## Records and reproduction

[Original scope](brief.json) · [design](../records/archive4-design-1.json) · [plan review](../records/archive4-review-1.json) · [public-data reconciliation](custody.json) · [eligibility](../records/elig4-analysis-1.json) · [independent eligibility review](../records/elig4-review-1.json)

[Locked inputs](lock.json) · [job registration](registration.json) · [worker](worker.py) · [verified Locust receipt](receipt.json) · [MLflow receipts](tracking.json) · [paired effects and all 20 differences](effects.json) · [native values, misses and trajectories](trajectories.csv) · [320 action histories in compressed JSON Lines](purchases.json.gz) · [aggregate v3 packet](evidence.json)

To rebuild, follow the [public coverage instructions](../library-screen/README.md) and run `python measured/ingest.py` from the project with the original archives and numerical environment. Verify all array hashes against [the catalog](catalog.json). Run `python measured/lock.py` to reproduce the exact two-frame staging directory. The registration lists the inputs for the offline worker. Preserve the pinned versions and use an isolated execution folder for a new replay. Compressed bytes can depend on ZIP or gzip metadata. [Collection](collect.py) verifies the original Locust receipt, recomputes policy comparisons and checks traces against registered data. [Offline checks](audit.py) use the public results directly.

Site IDs in purchases are zero-based positions in ascending registered ID order after roster filtering. The trajectory CSV gives the native registered ID of each best site. Histories and all effects are derived from public records. Raw detector frames and profile matrices are downloaded separately. The public source files use CC BY 4.0. Here their authors' measurements were indexed, screened, transformed and replayed.

## Sources

**[Marx et al., La–Co–Ni oxide films, public release](https://doi.org/10.5281/zenodo.15754300)** · [Methods](https://arxiv.org/abs/2509.12946) · [Wafer registry](https://db.mdi.ruhr-uni-bochum.de/object/241106-k3-1-106937)

**[Pukhareva et al., public release](https://doi.org/10.5281/zenodo.17525327)** · [Experimental methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12884461/)

## Hosted tracking

- [La-Co-Ni-O on MLflow](https://mlflow1.muicraft.com/#/experiments/44/runs/fbd51faf90c546c086de278ce46464eb) · 711 aggregate metrics checked by readback.
- [Ir-Pd-Pt-Rh-Ru on MLflow](https://mlflow1.muicraft.com/#/experiments/44/runs/d02dc91af5c4471db8f03008ae494e06) · 451 aggregate metrics checked by readback.
