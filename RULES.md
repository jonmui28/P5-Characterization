# P5 data and budget rules

**P5 data rule.** V3 may generate clearly labeled synthetic datasets for controlled tests. Every real measurement must already be public and reproducible from its release. No new physical experiments, private observations or simulated replacements for missing measurements. [Researcher amendment](mechanism/brief.json) · [Synthetic study](mechanism/README.md).

The earlier [archive-only directive](scale/public-only.json) remains the rule for real observations. The new permission covers generating synthetic benchmarks. Synthetic control studies can test mechanisms. Their scores cannot count as measured validation. Other tests still require a separate reviewed allocation.

The composition accounting convention remains in effect. [One or many characterizations](scale/composition-price.json) at an already purchased site consume zero additional composition credits. An attempted new composition costs one unit. In an archive replay, a paid site discloses only its permitted archived records. Cost never makes an unrecorded channel observable.

**Review disposition.** V3’s [first review](records/public-review-1.json) requested a distinction between reporting individual comparisons and drawing a study-wide conclusion. The [revised public-only design](records/public-design-2.json) passed [independent plan review](records/public-review-2.json). The verdict applies to the evidence rules. Every new scientific replay is still on hold until the public evidence check for that specific test passes.

In a separately cleared replay, report each matched start’s joint-policy best first reading minus the composition-only best at the same 32-composition limit. Count all attempts, including failures. If either lacks a valid reading, mark the pair undefined. Withhold pooled conclusions where the applicable aggregation, missing-pair treatment or evidence criterion has not been fixed. The absence of a new decision rule cannot retroactively change a published first reading.

## Decisions for the existing studies

| Study item | Disposition |
|---|---|
| Published HTEM pilot | Keep the [archived first-reading results](outcomes/paired.csv) and [public summary checks](public_check.py). A fresh replay from source needs a public release and reconstructible joins, source identities and archive digests. A private cache alone cannot certify that. |
| Confirmation and repeats | Omit confirmed comparisons wherever existing public repeat events, timing or independence are missing. Looking up a row twice cannot confirm it. Keep the earlier pilot's first readings separate. |
| Larger Ba–Cu–S candidate | Keep on hold. Four site-temperature entries and unknown rounding precision prevent qualifying the 207 provisional keys. The fixed-temperature ceiling of 55 misses the 132-recipe threshold. Resolve these questions only from existing public sources. The [two reserves](scale/README.md) have unresolved axes and processing rules. |
| Mechanism controls | Existing eligible measured records can support off-line policy comparisons, controls that reassign purchased profiles and comparisons of rankings on identical histories. No new physical or simulated scientific labels. Keep each arm’s paid history separate. |
| Five synthetic maps | Generation authorized. Label every simulation. Freeze the generator, policies, budget and controls before accessing outcomes. |
| Missing data | Log gaps. Require a separate outcome-blind review for a new source, change of endpoint or narrower interpretation supported by public records. Never repair a site with a private measurement, a future contributor promise, an unverified join or fabricated precision. |

## What agents should do before recommending a test

1. Identify an accessible public version and inspect the actual metadata and schema. Record a stable locator, version, file digests, access terms and a dated manifest. A live landing page or a paper about the data alone cannot establish the necessary fields.
2. Demonstrate the join entirely with publicly released data, including composition, identity, acquisition event, processing state, units, coverage, quality rules and cost. Establish exactly which measurements can be revealed at each step and which fields the policy cannot see. Account for selective reporting and failure attempts. Masking an otherwise public release preserves blindness in the decision process.
3. Determine the eligible pool without outcome-based filtering. Deduplicate using documented precision. Keep conditions comparable. If the test cannot be reproduced from the public record, remove it from the executable set. Do not substitute a different material family, price, budget or endpoint in response to performance.
4. Have the frozen designer and reviewer resolve the exact comparison, limits of inference and any remaining changes before a replay. A design may be accepted as an evidence audit while its dataset remains ineligible. Agent prompts and roles stay fixed within a study. Only later input evidence may change.

These rules distinguish a runnable archive-based test from a research idea. They do not grant a new execution budget. Existing public material can be analyzed on Locust once a particular replay is approved. Experimental and synthetic evidence must remain clearly labeled.

## How the directive reached v3

The [intake](records/public-intake.json) framed the request. The [first design](records/public-design-1.json) and [independent plan reviewer](records/public-review-1.json) received the same restrictions, composition pricing and masked scientific background. The [runner](public_scope.py) passes the binding constraints explicitly, using the existing role lock. Review records and public input digests are checked by [verify.py](verify.py).

Run `python verify.py` for an offline audit. On the original factory installation, `python verify.py --receipts` reconstructs the private handoff receipts without remote calls or measurements. This operation checks reproducibility of role inputs. Scientific source eligibility requires the separate evidence checks above.

## Adaptive synthetic grant

The [gated search campaign](gated/brief.json) used five independently reviewed jobs. Its separate budget covered 153,600 attempted compositions in simulations, including the held-out confirmation. The five experiment designs were informed by reviewed prior outcomes. No new measured inputs were used.
