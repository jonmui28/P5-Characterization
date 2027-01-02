# Can diffraction improve the best conductivity found on a budget?

**P5 data rule.** V3 may generate clearly labeled synthetic datasets for controlled tests. Every real measurement must already be public and reproducible from its release. No new physical experiments, private observations or simulated replacements for missing measurements. [Researcher amendment](mechanism/brief.json) · [Synthetic study](mechanism/README.md).

## [CAMEO with the persistent switch on two released libraries](handoff/README.md)

After 32 choices, the transfer improved the geometric mean of the best oxide resistance by 15.3% versus composition UCB. On the alloy its mean best hydrogen evolution response was 0.84% lower. It reached the best published site in eight of twenty starts on each spread. The P5 diffraction-boundary bonus reached 14 on the oxide and 13 on the alloy.

[Source settings](cameo/transfer.md) · [initial replay](cameo/README.md) · [reference correction](handoff/reference.json) · [final matched scores](handoff/comparison.csv)

## [Locust replay on measured public libraries](measured/README.md)

V3 cleared two of four thin-film libraries for a retrospective search. At 32 compositions, using diffraction and composition together lowered geometric mean best recorded resistance by 8.9% on La–Co–Ni–O. On Ir–Pd–Pt–Rh–Ru the joint method reached the largest published activity 12 times in 20 starts versus 9 for composition alone. The activity-score interval spans zero. A simpler diffraction boundary rule matched the joint score in 19 of 20 starts on each library.

[Library screen](library-screen/README.md) · [registered comparison](records/archive4-design-1.json) · [all 320 trajectories](measured/trajectories.csv) · [paired comparisons](measured/pairs.csv) · [MLflow experiment](https://mlflow1.muicraft.com/#/experiments/44)

## [Five adaptive diffraction experiments](gated/README.md)

V3 designed and ran four exploratory trials, then tested one unchanged policy on 200 fresh synthetic libraries. At 32 paid sites, the gated search beat composition alone once, tied 393 times and lost six times. Both strategies missed the true optimum in 161 of the ties. All five primary family intervals included zero.

[Search decisions](gated/rounds.md) · [Full summary](gated/by-family.csv) · [Locust and MLflow receipts](gated/5/tracking.json)

## [Independent-library replication](replication/README.md)

Across 200 newly generated libraries, adding diffraction to the search produced 54 wins, 292 ties and 54 losses against composition alone. Each search bought 32 sites. All five library-level confidence intervals included zero. In 254 ties both strategies found a global optimum. In 38 ties both fell short. The new controls followed their own search histories to isolate the contribution of sharing information.

[Reviewed interpretation](records/transfer-analysis-1.json) · [Paired results](replication/paired.csv) · [Five verified MLflow records](replication/tracking.json)

## [Synthetic search results](mechanism/README.md)

V3 compared seven strategies over 20 shared starts on each of five 231-site maps. The joint policy tied composition alone in 68 of 100 paired starts. Its largest mean advantage occurred with a linked spectral signal and a peak inside a phase. Every primary interval included zero. [Locust job 202660](mechanism/README.md#locust-replication) reproduced every purchase and nomination. [Scores](mechanism/pairs.csv) · [review history](records/maps-review-2.json)

## New cost rule and larger candidate

**[V3 selected the Ba–Cu–S spreads on quartz](scale/README.md)** for the next eligibility check. The frame covers 220 sites across five accessions. At a provisional increment of 0.1 percentage point there are 207 composition keys. Four recorded site-temperature settings prevent assuming this is one fixed-process library. The candidate is on hold. There have been no scale-up trials.

Only a new composition consumes a unit. One or multiple characterizations on the same paid site cost zero extra composition credits. V3’s reviewed comparison gives **every policy 32 sites, including the eight starts**. The pricing below belongs to an earlier completed pilot.

[Role decisions](records/scale-design-2.json) · [Price contract](scale/composition-price.json) · [Custody review](records/custody-review-1.json)

## Historical 44-site pilot

**The combined policy did not beat composition alone on either archived library.** V3 completed 560 retrospective searches on two measured thin-film libraries. The policies saw different measured profiles and often chose different sites. The highest purchased **first** reading was usually the same when diffraction was bundled. Paying an extra credit per scan made the combined policy worse on average in both libraries.

[Study question](goal.json) · [Database screen](DATA.md) · [Paired results](outcomes/paired.csv) · [Locked v3 analysis](records/results-analysis-1.json) · [Independent review](records/results-review-1.json) · [Code and audit](REPLAY.md)

[Why first readings only](DATA.md) · [Scientific and price lock](EXECUTION.md) · [Experimental provenance](EXECUTION-NOTES.md)

## Experimental result

Each test compares the combined policy (joint property prediction plus boundary search) against composition-only Gaussian process optimization. For each of 20 shared starting sets, take the best observed conductivity that the policy actually bought. The difference below is **combined minus composition only**. A negative number favors composition alone. Units follow the HTEM convention, nominal S/cm.

| HTEM library | Diffraction charge | Composition only | Combined | Paired difference | Wins / ties / losses |
|---|---|---:|---:|---:|---:|
| 6626 · Cu–O–Zn | Bundled | 0.001722 | 0.001722 | 0 | 0 / 20 / 0 |
| 6650 · Cu–Sb–Se | Bundled | 0.231730 | 0.231625 | −0.000105 | 0 / 17 / 3 |
| 6626 · Cu–O–Zn | Extra | 0.001722 | 0.001654 | −0.000068 | 0 / 9 / 11 |
| 6650 · Cu–Sb–Se | Extra | 0.231730 | 0.228375 | −0.003355 | 0 / 5 / 15 |

**Primary result unavailable.** The archive supplies one transport field per site. No independent confirmation history could be certified. The original endpoint requires a repeat at each of two nominees. It has **zero evaluable pairs**. The table reports the prespecified secondary first-reading outcome under the [limited replay protocol](EXECUTION.md). A repeated lookup of the same database field would add no evidence. These results concern search behavior within two fixed historical libraries. They do not establish reproducible conductivity gains, new discoveries or physical prices.

After reserving two of the 30 credits for repeats, all arms could buy 28 of 44 sites under bundled pricing. Under surcharge the structural policies could buy only 14, while the baseline retained 28. No repeat credit was spent elsewhere. The price comparison is a hypothetical opportunity cost. The more expensive histories follow the same policy until they run out of sites they can afford. There was no trial of selective scan purchase.

![Paired outcomes for all linked and shifted diffraction policies](outcomes/comparison.png)

## What v3 learned from the search

**1. Diffraction changed behavior.** The combined policy selected a different trajectory from composition alone on every bundled start in both libraries. On its own history it chose a different site from plain composition scoring in 165 of 400 adaptive decisions on 6626 and 93 of 400 on 6650. Changes in decisions and improvements in the best result are distinct.

**2. The small libraries make final scores hard to separate.** In a post-search check, composition alone reached the highest archived reading in 20 of 20 starts on 6626 and 18 of 20 on 6650. The combined policy reached it in 20 and 15. Six and three starts respectively already included a library-best site before adaptive choices. These are archive ceilings calculated after scoring. No policy saw them during selection. [Ceiling checks](outcomes/diagnostics.csv)

**3. Shared prediction alone was the one encouraging lead.** With bundled costs on 6650 it beat composition once, tied 19 times and lost none. The mean advantage was 0.000035 S/cm, with the interval reaching zero. On 6626 all paired endpoints tied. The bundled shared arm also made different choices when conductivity–profile covariance was removed on the same history. That tells us to investigate the mechanism. It does not establish a repeatable benefit.

## A question from the reviewer

The [reviewer](records/results-review-1.json) asked whether a covariance change was directly responsible for the winning selection. A separate **post-review** check joined the archived prospective rank tables to the later paid readings. In the lone shared-model win, start 5 on 6650, zeroing only cross-covariance would change the choice at purchase 13. That purchase did not improve the incumbent. The top purchased reading came from a choice where disabling covariance would have selected the same site on that history. An earlier changed decision could still have affected the later trajectory.

On 6650 the shared-only covariance check changed 20 of 400 adaptive choices and only two of those choices improved the incumbent. On 6626 it changed 40 of 400 and two improved the incumbent. Even that statistic lacks the return that the alternative decision would have produced under its own subsequent history. On paid sites the mean absolute prediction error of the shared model was slightly higher than its covariance-disabled counterpart in both bundled libraries. This is a selected-site diagnostic, with no new model fits or outcome calls. [All diagnostic histories](outcomes/same-history.csv) · [Mechanism summary](outcomes/mechanisms.csv)

## Controls and uncertainty

C uses composition and paid conductivity alone. B adds a bonus near uncertain spectral group boundaries. S models paid diffraction scores jointly with conductivity. J combines both ideas. Each of B, S and J also has a control with reassigned profiles. All arms start from the same eight sites in a matched campaign. Every policy ranks every unselected site and can respond to its own newly revealed history. V3 roles stayed fixed. The numerical worker made the acquisition decisions without live model calls between sites.

| Library | J minus C, bundled | J minus C, surcharge |
|---|---:|---:|
| 6626 | 0 [0, 0] | −0.000068 [−0.000102, −0.000037] |
| 6650 | −0.000105 [−0.000210, 0] | −0.003355 [−0.005495, −0.001549] |

Brackets give paired 95% percentile intervals over 10,000 resamples of the 20 start sets. Each library stays separate. The same sites and archived observations recur across starts. These intervals cannot measure reproducibility across new films. A zero-width interval describes identical results on these starts. Cross-arm findings beyond the planned comparison are exploratory.

[All seven strategies](outcomes/arms.csv) · [84 paired contrasts](outcomes/paired.csv) · [Effect of surcharge](outcomes/extra-minus-bundle.csv) · [Campaign ledger](outcomes/starts.csv) · [Per-start diagnostics](outcomes/diagnostics-pairs.csv)

## Applicability and next experiment

The experimental evidence comes from public thin-film measurements in the [High Throughput Experimental Materials database](https://htem.nlr.gov/). The [archive screen](DATA.md) documents specimen joins, selection, coverage, incomplete provenance and missing repeat histories. Both libraries are small, each contains a single composition spread, and eligibility was restricted to complete initial coverage. There was no physical lab run.

V3’s [accepted interpretation](records/results-analysis-1.json) suggests testing shared prediction alone against the same model with covariance disabled, a disrupted-profile control, combined search and composition alone. A meaningful next library would have independent same-site repeats and many more candidates than the paid budget. Keep an untuned composition-only reference. Check whether changes in choices actually lead to higher confirmed conductivity. No prompt or policy was modified using results in this run.

The five mechanism tests now run under a separate [simulation registration](mechanism/registration.json). The eligibility checks below still govern archived measurements.

## How to inspect this campaign

V3 used its locked research roles for literature and source screening, design, review, analysis and independent results review. The [study scope](goal.json) and [first design review](records/review-1.json) remain visible. The original [research plan](PROTOCOL.md) describes the confirmed study. Here the search is an expressly limited feasibility campaign.

- [Admission decision](records/eligibility-analysis-1.json) and [review](records/eligibility-review-1.json)
- [V3 database search](records/archive-search.json) and [pinned public documentation](metadata.json)
- [Site coverage](screening.json), [method and cost lock](EXECUTION.md), [input hashes](execution.json) and [Slurm and custody checks](outcomes/custody.json)
- [Audit workflow](REPLAY.md) and [role lock](roles.lock.json)

Run `python verify.py` and `python public_check.py` for the offline checks. See [reproduction notes](REPLAY.md) for the distinction between a packet audit and a private trajectory replay.

**Tracking.** Verified by remote readback for [five simulations](mechanism/tracking.json) and [four archive comparisons](outcomes/tracking.json).
