# P5 · Synthetic tests of characterization-guided search

**V3 changed where it searched. A reliable gain in the best property found remains unresolved.** The combined strategy won 18 paired searches, tied 68 and lost 14. These counts describe shared starts across five related maps. The 100 comparisons share noise, profiles and compositions.

All inputs and responses here are **generated**. The generator simulates two moving diffraction peaks, a smooth phase transition and a conductivity-like score. No laboratory measurements enter these numbers. The public archive study has its [own evidence](../outcomes/). The [researcher amendment](brief.json) permits synthetic generation. Real measurements must already be publicly reproducible.

## What changed the search?

Each campaign can buy 32 distinct compositions from 231, starting with eight shared IDs. A characterization costs zero additional compositions. The optimizer can only see profiles from compositions it has purchased. Profiles arrive after the starts and then after each pair of purchases. Every policy selects 24 more sites, one at a time, using the newly available information. The policy definitions stay fixed.

- **C** uses composition and the initial property readings. It ranks untried sites by the Gaussian process posterior mean plus one standard deviation.
- **B** adds a bonus for predicted uncertainty about phase membership. It learns two profile clusters from the eight starting profiles.
- **S** jointly predicts the property and two principal component scores from paid spectra.
- **J** combines B and S. This is the primary comparison against C.
- Three controls reassign the same spectra within each release batch so every profile is attached to a different purchased site. This tests site linkage. It also disrupts spatial alignment.

The data generator places a high-property ridge near the phase transition or farther inside a phase. A second part of the score either tracks spectral peak shifts or uses the same values reassigned across compositions. This permutation can change how easy it is to predict the property using composition alone. The fifth map removes the ridge and uses the reassigned signal. This null control still has chance correlations.

## Paired results

Higher is better. Δ is J minus C in simulated S/cm. The primary endpoint is the highest first reading among all 32 paid sites. The secondary endpoint is the higher of two independent repeat readings, released after the two top sites were nominated. The measurements and noise are fixed before any policy runs.

| Peak and property signal | Mean Δ | Paired 95% interval | Wins / ties / losses | Repeat Δ |
|---|---:|---:|---:|---:|
| At boundary, linked | +0.039 | [0.000, 0.102] | 2 / 18 / 0 | +0.035 |
| At boundary, reassigned | +0.071 | [−0.096, 0.349] | 1 / 15 / 4 | +0.139 |
| Inside phase, linked | +0.572 | [−0.067, 1.322] | 4 / 15 / 1 | +0.628 |
| Inside phase, reassigned | −0.198 | [−0.971, 0.556] | 4 / 12 / 4 | −0.163 |
| No ridge, reassigned | +0.016 | [−0.032, 0.065] | 7 / 8 / 5 | +0.065 |

The intervals resample the 20 paired starts 10,000 times using common draws across all comparisons. They describe variation within the fixed simulations. All five primary intervals include zero. The secondary null interval excludes zero, despite the missing ridge. That result highlights how much a single realization and the choice of endpoint can matter.

**The most favorable map also had many ties.** On the linked interior map the joint policy found a mean best reading of 15.603, compared with 15.031 for composition alone. The boundary bonus alone yielded 15.458. Sharing alone matched composition alone on all 20 starts. The joint advantage over boundary weighting averaged 0.145 with 18 ties, one win and one loss. Breaking the link changed the baseline too. The interaction between the two mechanisms remains uncertain.

**Better phase identification can coexist with uncertain search gains.** On that same interior map, after orienting the clusters using the starting sites, J classified 377 of 480 later paid profiles correctly. With shifted profiles that fell to 269. Before acquisition, the corresponding counts were 353 and 280. The trajectories can visit different sites. Treat these as descriptions of each policy's path.

**What changed the decisions?** On those 480 joint decisions, removing the phase bonus changed 169 choices. Removing the target–spectrum covariance while retaining the identical bonus changed 31. After disabling covariance and removing the bonus, the new target variance alone changed 40 choices relative to ordinary C on that history. These counts can overlap. They are single-step diagnostics evaluated on J histories. The full policy trajectories measure cumulative search performance. The assumed standardized noise was 0.05. The generator's 0.2 divided by the frozen starting SD ranged from 0.064 to 0.608, so the search model understated noise.

**Next test.** Repeat the registered contrasts on independently generated libraries and noise draws. Compare matched strategies across independent realizations and add a full trajectory with the target variance adjustment retained and cross-covariance disabled. This would isolate the value of sharing more directly. Keep this run as the original analysis.

## Study record

The first [design review](../records/maps-review-1.json) requested a correction to the covariance comparison. The [revised plan](../records/maps-design-2.json) received [independent clearance](../records/maps-review-2.json). The [locked worker](worker.py) reuses the historical search implementation and the composition-only tariff, with a separate 32-attempt cap and no composition charge for repeat scoring. [V3 analysis](../records/mechanism-analysis-1.json) and [independent review](../records/mechanism-review-1.json) used aggregate simulation evidence. The agents designed and assessed the study. Fixed numerical policies made the individual purchase decisions.

### Locust replication

**Slurm job 202660 completed successfully.** V3 ran the locked worker on Locust and verified the checksums of all 11 returned files. The independent scoring pass checked 700 campaigns and 2,030,400 candidate records. The original v3 review and its [evidence](evidence.json) remain tied to the local validation run.

Locust reproduced all 22,400 purchases in order and both nominations in every campaign. The 250 paired comparisons and 16 mechanism comparisons matched byte for byte. In the other four CSVs, only diagnostics differed, by at most 2 × 10⁻¹³ in absolute value. The five synthetic maps, noise arrays and starts are the same in both executions. This confirms computational reproducibility. The count of independent studies stays the same.

[Locust receipt and output hashes](locust/receipt.json) · [Locust histories](locust/paths.json.gz) · [MLflow verification](locust/tracking.json) · [Original local audit](audit.json) · [Original five series](tracking.json)

Run `python mechanism/replay.py` offline from the project root to verify the public cluster histories against the audited local choices, release schedule and nominations. To check the score hashes independently, rescore the complete returned job in a separate checkout as described below. The original [paired table](pairs.csv) and [mechanism contrasts](effects.csv) serve both executions.


- [Registration](registration.json), [worker and input hashes](freeze.json), [generator](generate.py), [fixture metadata](fixture.json) and [synthetic arrays](synthetic.npz).
- [All 700 action histories](paths.json.gz), [run scores and both nominees](histories.csv), [policy summaries](policies.csv) and [all 20 differences per comparison](pairs.csv).
- [Between-map contrasts](effects.csv), [common-site errors and purchase overlap](overlap.csv) and [candidate-level diagnostic summaries](candidates.csv). Native candidate streams are regenerated by the worker. Each adaptive shared choice stores eight float64 vectors followed by five byte rank vectors. Each vector follows ascending eligible ID order. See [scoring checks](report.py).
- [Evidence sent to v3](evidence.json) contains simulation aggregates. Raw candidate streams, SSH connection settings and provider traces stay outside Git.

## Reproduce

From the project root use Python and the NumPy version in [registration.json](registration.json). Run `python mechanism/check.py` to regenerate the arrays in memory, audit the public histories, and independently recompute the paired scores and intervals. Run `python verify.py` to verify frozen role receipts. Both commands are offline.

For a new execution, `python mechanism/stage.py` checks the registered inputs and prepares the job in `.local/maps`. Use the installed factory Locust runner with that job and your own approved profile. Pass the returned job directory to `python mechanism/report.py DIRECTORY` in a separate checkout. To reproduce the local validation copy the staged script and its listed inputs to a fresh directory and run `python worker.py` there on one thread. The original aggregate evidence is pinned by the review records. Compare histories and scores before considering any change to the reviewed report.
