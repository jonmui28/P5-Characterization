[Synthetic addendum](mechanism/README.md) governs generated maps. This page describes the historical pilot.

**Planning archive.** The original design had a zero allocation. The [experimental replay](README.md) proceeded under a [separate restricted feasibility scope](EXECUTION.md) after the requested archive search. No independently confirmed endpoints or synthetic maps were available for that replay.

**P5 data rule.** V3 may generate clearly labeled synthetic datasets for controlled tests. Every real measurement must already be public and reproducible from its release. No new physical experiments, private observations or simulated replacements for missing measurements. [Researcher amendment](mechanism/brief.json) · [Synthetic study](mechanism/README.md).

# Which decisions would a diffraction profile change?

[Reviewed design](records/design-2.json) · [Independent decision](records/review-2.json) · [Experimental screen](DATA.md)

The primary question is whether using a diffraction profile helps the search find a higher independently confirmed conductivity **under the same small budget**. The factory chose a single experimental property and direction for a first pilot. The method remains a proposal.

## Three ways to make a measured pattern useful

Composition-only search fits conductivity as a function of composition and favors a high predicted value or a location where prediction is uncertain. The score adds one posterior standard deviation to the mean. It receives every permissible composition and all of its paid conductivity measurements.

Every structural policy uses a full intensity vector on a documented diffraction grid. Each valid pattern has its minimum removed and is normalized by its Euclidean norm. Learn up to two principal components from usable profiles at the eight starting sites, then freeze the representation. Later sites can update a policy’s beliefs without changing that basis. If all starting profiles are unusable, the policy falls back to composition. Record this fallback.

| Policy | How the next decision can change | Main risk |
|---|---|---|
| Boundary | Group initial paid diffraction scores into two spectral groups. Estimate the probability of group membership from composition. Give compositions between groups a higher priority. | The best conductor may be well inside a group, or the groups may reflect processing variation. |
| Shared prediction | Fit a joint model of conductivity and paid profile scores. Their covariance can change the estimated conductivity or uncertainty of a candidate. | Sparse evidence can suggest false correlations. With all outputs observed at identical sites, the auxiliary data may leave the ordering effectively unchanged. |
| Combined | Apply the boundary bonus to the shared model’s ranking. | Two useful signals can still direct too much effort to the same region. |

Each of those three policies has a disrupted-pair control. The search receives real paid profiles in a different site assignment inside each release block. It retains every past assignment. Together with composition-only search, that makes **seven policies**. The disrupted pairing tests the importance of assigning the right scan to its site. It also disturbs spatial alignment, so interpreting the contrast as a pure effect of structure given composition would require additional evidence.

The phase-search idea draws on [CAMEO](https://doi.org/10.1038/s41467-020-19597-w). The shared prediction idea draws on [PIMA](https://arxiv.org/abs/2202.03242). The factory proposes a smaller model to suit the budget. A spectral group is a hypothesis about materials structure. Calling it a physical phase would require independent evidence.

## Why synthetic data matter

V3 specified a family of **231-site ternary maps with a 256-channel profile per site**. Two peaks exchange intensity near a curved transition. The gap between that transition and a conductivity maximum can be controlled. A second variation changes peak positions. Use the same random realizations across arms and matched conditions.

| Controlled case | Conductivity peak | Extra variation in conductivity | What to examine |
|---|---|---|---|
| 1 | Near transition | Shares a term with peak positions | Can the two signals work together? |
| 2 | Near transition | The same term permuted across sites | Can boundary information still be useful? |
| 3 | Away from transition | Shares a term with peak positions | Can shared prediction help when the boundary rule misleads? |
| 4 | Away from transition | The same term permuted across sites | Does the bonus spend scarce calls in the wrong place? |
| 5 | No designed transition peak | Only the permuted term and noise | Does an apparent advantage persist without designed structural relevance? |

A permutation preserves the distribution of that term but can change how easy it is to predict from composition alone. Compare the composition-only errors across maps before attributing a loss to broken information sharing. A single finite null can also have accidental alignment. These are prospective interventions, with no simulated performance reported. The exact equations, seeds and checks are in controls 13–15 of the [machine-readable record](records/design-2.json).

## What gets paid

Start every arm with the same eight distinct selections within a campaign. Use 20 paired starting sets per eligible library or map. The two price schedules use identical starts. Under each schedule, the policy has 30 credits in total, including two reserved for confirmation.

| Cost schedule | Composition-only purchases | Characterization purchases | Reserved confirmations per policy |
|---|---:|---:|---:|
| Bundled profile with property | 8 + 20 adaptive sites | 8 + 20 adaptive sites | 2 |
| One extra credit per profile | 8 + 20 adaptive sites | 8 + 6 adaptive sites | 2 |

The composition-only arm cannot inspect profiles even at bundled cost. Failed purchases consume budget. In adaptive search the property arrives after the choice. Profiles arrive after each pair of adaptive purchases. Holding the release timing constant across correct and disrupted assignments avoids comparing different speeds of information. At the end, nominate two distinct leading sites from paid first readings and use the independently archived repeat attempts in the locked order. No independent repeat means no confirmed score.

Seven arms × two prices × 20 starts × 30 credits gives **8,400 prospective credits per library or map**. Five synthetic cases and two eligible experimental libraries would require at most 58,800 credits. These are replay credits. They describe future information access, not money spent.

## What would count as evidence?

**Primary comparison.** At bundled prices subtract the composition-only best confirmed repeat from the combined policy’s best confirmed repeat in S/cm, on matched starts. Positive favors the combined strategy. Report missing confirmations, unresolved outcomes, coverage, ties and harms alongside paired differences. Analyze an initial-only archive separately. The reviewer rejected an earlier rule that accidentally required complete repeats even for this secondary question.

**Reasoning check.** Before each decision, save the paid history, pending channels, forecast, uncertainty, bonus, ranking, selected site and cost. On the identical history, set only the target–structure cross-covariances to zero, leaving the boundary score unchanged. If the ranking stays the same, shared prediction has limited evidence for driving that decision. Then check whether the subsequent improvement actually occurred. A better map or a nicer reconstruction alone earns no performance credit.

**Limits.** Starts measure variation inside each fixed archive. They cannot stand in for independent material systems. All 21 arm pairs per cost schedule are reported, with the primary contrast designated before replay. Uncertain, negative and failed cases remain visible. The proposed intervals measure uncertainty over starts. There is no numerical threshold for broad scientific adoption.

## Changes requested by the reviewer

| First draft issue | Revision |
|---|---|
| Independent repeats required even for an exploratory comparison | Establish two explicit evidence tiers using masked coverage. |
| Reassigning profiles repeatedly rewrote paid histories | Freeze the disrupted pairing at release, using the same block timing as the intact policy. |
| Shared prediction might never alter a decision | Compare prospective scores and winners with covariance disabled on the same paid history. |
| A synthetic comparison changed more than the intended information link | Permute the same term across sites and track the remaining predictability difference. |

[First proposal](records/design-1.json) · [Required changes](records/review-1.json) · [Revised proposal](records/design-2.json) · [Review decision](records/review-2.json)

**Original design, superseded for future work.** The historical proposal describes mechanisms. Researcher instructions now rule out generating new maps, scans and labels. Remove any test without a compatible existing public fixture. The later [first-reading pilot](EXECUTION.md) used archived measurements.
