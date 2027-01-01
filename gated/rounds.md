# Five searches designed by v3

All outputs are synthetic. The units are simulated S/cm. Gate and change counts refer to adaptive decisions. A change uses a different site than composition would select from the gated history. Each matched start contributes one paired endpoint. Intervals resample whole libraries. The profiles in D were reassigned only among purchased sites in the same release. [Protocol and interpretation](README.md).

## Round 1 · J, MAE, 6 minimum, 5% margin, window all

[Proposed method](../records/gate1-design-1.json) · [Plan lock](1/seal.json) · [Locust job 202969](1/receipt.json) · [V3 assessment review](../records/learn1-review-2.json) · [MLflow readback](1/tracking.json)

Round 1 missed both forecasts of improved interior search and met all four forecasts of fewer observed substantial losses relative to ungated J. The gate never opened, and G tied composition on every matched start in each family, including numerous starts that missed the optimum. This establishes zero observed improvement and zero incremental harm against composition under the tested synthetic conditions. It leaves selective prevention of harmful spectral choices, predictive relevance, alignment effects and population harm reduction unresolved. Ungated J produced substantial gains and losses, with negative observed means and paired intervals spanning zero in every family. Neither prespecified adaptation contingency was satisfied. Resolving whether the 5% margin suppressed favorable round-1 predictions requires the original paired loss histories. A zero-margin experiment on fresh libraries would evaluate a different prospective policy. No fit-ranking rule applies, and no configuration is established for confirmation. Missing diagnostics, harm-rate uncertainty and four outstanding rounds preclude a final five-round judgment. These results provide no laboratory or measured-material validation.

| Setting | G−C [95%] | Better / tie / worse | Loss ≥1 | G−U | G−D | Gate open / changed | Distinct paid sets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boundary, linked | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.2434 | +0.0000 | 0 / 0 | 0 / 40 |
| Boundary, reassigned | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.1887 | +0.0000 | 0 / 0 | 0 / 40 |
| Interior, linked | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.1147 | +0.0000 | 0 / 0 | 0 / 40 |
| Interior, reassigned | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.2763 | +0.0000 | 0 / 0 | 0 / 40 |
| No ridge | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.4735 | +0.0000 | 0 / 0 | 0 / 40 |

[V3 handoff](1/history.json) · [All trajectory scores](1/runs.csv) · [All purchase histories](1/purchases.json.gz) · [Decision diagnostics](1/decisions.csv) · [All paired comparisons](1/summary.json)


## Round 2 · J, MAE, 6 minimum, 0% margin, window all

[Proposed method](../records/gate2-design-1.json) · [Plan lock](2/seal.json) · [Locust job 202970](2/receipt.json) · [V3 assessment review](../records/learn2-review-2.json) · [MLflow readback](2/tracking.json)

At 32 synthetic attempts, the zero-margin cumulative-MAE gate changed purchases but missed both prospective interior improvement forecasts. Only edge_break had a positive primary mean, and every primary 95% and 99% interval included zero. G incurred fewer observed substantial losses than ungated J in three non-null families and equal counts in the fourth. The paired comparisons establish one newly incurred G harm in each interior family and one or two in null, despite net reductions in those families. In null, the ungated disadvantage and G−U advantage excluded zero at 95% only. The evidence supports reduced J exposure and a mixed gain–loss tradeoff on these starts. Reliable improvement, population harm reduction, predictive selectivity and a site-alignment mechanism remain unresolved. The reviewed plan's contingency for examining removal of J's ranking bonus is satisfied. The proposer retains the next design choice. No fit-selection or adoption rule applies. Two exploratory rounds and untouched confirmation remain before a five-round judgment. No laboratory or measured-material conclusion follows.

| Setting | G−C [95%] | Better / tie / worse | Loss ≥1 | G−U | G−D | Gate open / changed | Distinct paid sets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boundary, linked | -0.0244 [-0.0738, +0.0102] | 2 / 36 / 2 | 0 | +0.1035 | +0.0103 | 173 / 77 | 15 / 40 |
| Boundary, reassigned | +0.1220 [-0.0731, +0.4337] | 2 / 35 / 3 | 0 | -0.0199 | +0.2228 | 190 / 89 | 20 / 40 |
| Interior, linked | -0.0995 [-0.2918, +0.0000] | 0 / 37 / 3 | 1 | +0.0624 | -0.0738 | 212 / 76 | 21 / 40 |
| Interior, reassigned | -0.0219 [-0.2307, +0.1627] | 3 / 36 / 1 | 1 | -0.0027 | +0.0553 | 215 / 110 | 20 / 40 |
| No ridge | -0.0123 [-0.3865, +0.3739] | 2 / 34 / 4 | 3 | +0.3532 | +0.0157 | 181 / 91 | 21 / 40 |

[V3 handoff](2/history.json) · [All trajectory scores](2/runs.csv) · [All purchase histories](2/purchases.json.gz) · [Decision diagnostics](2/decisions.csv) · [All paired comparisons](2/summary.json)


## Round 3 · S, MAE, 6 minimum, 0% margin, window all

[Proposed method](../records/gate3-design-1.json) · [Plan lock](3/seal.json) · [Locust job 202971](3/receipt.json) · [V3 assessment review](../records/learn3-review-2.json) · [MLflow readback](3/tracking.json)

At 32 synthetic attempts, round 3's gated shared-only policy produced one small observed improvement in inside_link and one small loss in inside_break. Every primary 95% and 99% interval includes zero. G incurred no substantial losses against composition in the four non-null families, where ungated S incurred one in edge_break. In null, G retained one of U's two substantial losses. Under the declared shared bootstrap, U's null harms occurred in distinct libraries, giving analytical empirical harm intervals of [0%,12.5%] at 95% and [0%,15%] at 99%. The gate reduced exposure to S and sometimes avoided losses while also foregoing large gains. Reliable improvement, population harm reduction, predictive selectivity, a site-alignment benefit and a causal effect of removing boundary weighting remain unresolved. The reviewed earlier-access contingency is satisfied, leaving the next design choice to the proposer. No fit-ranking rule applies and no configuration has been selected for confirmation. The remaining exploration and exact untouched replication are required for a five-round judgment. These synthetic search results provide no laboratory or measured-material validation.

| Setting | G−C [95%] | Better / tie / worse | Loss ≥1 | G−U | G−D | Gate open / changed | Distinct paid sets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boundary, linked | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.0175 | -0.0481 | 216 / 18 | 6 / 40 |
| Boundary, reassigned | -0.0060 [-0.0181, +0.0000] | 0 / 39 / 1 | 0 | +0.0425 | +0.0022 | 175 / 15 | 6 / 40 |
| Interior, linked | +0.0040 [+0.0000, +0.0120] | 1 / 39 / 0 | 0 | +0.0120 | +0.0000 | 132 / 14 | 6 / 40 |
| Interior, reassigned | -0.0044 [-0.0133, +0.0000] | 0 / 39 / 1 | 0 | -0.0224 | -0.0044 | 183 / 17 | 7 / 40 |
| No ridge | -0.0295 [-0.0884, +0.0000] | 0 / 39 / 1 | 1 | -0.0160 | -0.0179 | 176 / 18 | 8 / 40 |

[V3 handoff](3/history.json) · [All trajectory scores](3/runs.csv) · [All purchase histories](3/purchases.json.gz) · [Decision diagnostics](3/decisions.csv) · [All paired comparisons](3/summary.json)


## Round 4 · S, MAE, 4 minimum, 0% margin, window all

[Proposed method](../records/gate4-design-1.json) · [Plan lock](4/seal.json) · [Locust job 202972](4/receipt.json) · [V3 assessment review](../records/learn4-review-2.json) · [MLflow readback](4/tracking.json)

At 32 synthetic attempts, round 4 missed both prospective interior-improvement forecasts and met all four forecasts of fewer observed substantial harms than ungated S. G recorded no latent wins against composition in any family and one loss of 0.947495 simulated S/cm in inside_break. Its limited changes avoided all observed substantial U harms while also foregoing substantial gains. The evidence supports a descriptive gain–loss tradeoff. Predictive selectivity, a causal benefit of earlier eligibility, site-alignment benefit, reliable search improvement, population harm reduction and equivalence remain unresolved. The reviewed plan's later-access proposal contingency is satisfied, and the mixed outcomes require consideration of all four exploratory configurations. No fit-ranking rule applies. The researcher retains confirmation selection, and the untouched fifth round remains necessary for a final five-round judgment. These synthetic results provide no laboratory or measured-material validation.

| Setting | G−C [95%] | Better / tie / worse | Loss ≥1 | G−U | G−D | Gate open / changed | Distinct paid sets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boundary, linked | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.1058 | +0.0000 | 214 / 17 | 8 / 40 |
| Boundary, reassigned | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | -0.1089 | -0.1056 | 245 / 18 | 8 / 40 |
| Interior, linked | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | +0.0844 | -0.0261 | 201 / 15 | 4 / 40 |
| Interior, reassigned | -0.0237 [-0.0711, +0.0000] | 0 / 39 / 1 | 0 | +0.0533 | +0.0000 | 181 / 23 | 8 / 40 |
| No ridge | +0.0000 [+0.0000, +0.0000] | 0 / 40 / 0 | 0 | -0.0128 | +0.0000 | 139 / 17 | 4 / 40 |

[V3 handoff](4/history.json) · [All trajectory scores](4/runs.csv) · [All purchase histories](4/purchases.json.gz) · [Decision diagnostics](4/decisions.csv) · [All paired comparisons](4/summary.json)


## Round 5 · S, MAE, 6 minimum, 0% margin, window all

[Proposed method](../records/gate5-design-1.json) · [Plan lock](5/seal.json) · [Locust job 202976](5/receipt.json) · [V3 assessment review](../records/learn5-review-2.json) · [MLflow readback](5/tracking.json)

The formal five-round scientific judgment and affected round 5 confirmation estimates are held for audit under the prospective stopping rule. The exact round 3 configuration match is verified, while compliant execution on untouched libraries is unverified. If the original records establish compliance, the reported results would challenge the proposed interior-linked search improvement and site-alignment benefit. The inside_link G−C estimate was −0.042010 simulated S/cm and G−D was −0.035038, with both prescribed intervals containing zero. G−U was −0.198970, with both intervals below zero. The nonpositive inside_break forecast and the observed null harm forecast were met. The conditional paired evidence supports a descriptive tradeoff in which reduced spectral exposure accompanied avoided losses and forgone gains. It leaves predictive selectivity, reliable population protection, general search superiority, equivalence and a causal alignment mechanism unresolved. The reviewed plan would retain composition as the fixed reference in the absence of demonstrated advantage. No fit-ranking or adoption rule applies. The most informative unresolved distinction is whether cumulative prediction errors discriminate helpful from harmful purchases beyond restricting exposure. No further experiment is available under this grant, and any future design choice remains with the proposer. No additional experiment is required to correct this analysis. No laboratory or measured-material conclusion follows.

| Setting | G−C [95%] | Better / tie / worse | Loss ≥1 | G−U | G−D | Gate open / changed | Distinct paid sets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boundary, linked | +0.0000 [+0.0000, +0.0000] | 0 / 80 / 0 | 0 | +0.0938 | +0.0000 | 329 / 26 | 5 / 80 |
| Boundary, reassigned | -0.0123 [-0.0392, +0.0022] | 1 / 78 / 1 | 1 | +0.0533 | -0.0140 | 304 / 24 | 10 / 80 |
| Interior, linked | -0.0420 [-0.1251, +0.0000] | 0 / 78 / 2 | 1 | -0.1990 | -0.0350 | 342 / 43 | 13 / 80 |
| Interior, reassigned | -0.0039 [-0.0118, +0.0000] | 0 / 79 / 1 | 0 | +0.0895 | -0.0039 | 407 / 36 | 12 / 80 |
| No ridge | -0.0126 [-0.0367, +0.0000] | 0 / 78 / 2 | 0 | -0.0339 | +0.0000 | 359 / 36 | 14 / 80 |

[V3 handoff](5/history.json) · [All trajectory scores](5/runs.csv) · [All purchase histories](5/purchases.json.gz) · [Decision diagnostics](5/decisions.csv) · [All paired comparisons](5/summary.json)
