# Which public libraries should P5 examine next?

**Check La–Co–Ni–O first for a conductivity search.** Use the three alloy libraries to test transfer to a different property, the hydrogen evolution reaction (HER). Each library is larger than the earlier 132-composition size screen. Numbers here refer to file coverage and recipe counts. All four remain on hold for search. No optimizer ran and the prior campaign budgets are closed.

The user allows only existing public measurements for this real-data question. New computations on synthetic inputs remain a separate undertaking. We screened chemistry, identifiers, profile arrays, finite labels and coarse instrument validity. We did not use target magnitudes to pick sites, compare optimizers or rank chemical systems. Keep site responses hidden from the designer and the search policies.

## Coverage checked in source files

| Single spread | Chemistry / full XRD | Objective rows with composition and XRD | Recipe keys, provisional 0.1 at.% | Main limitation |
|---|---:|---:|---:|---|
| La–Co–Ni–O | 342 / 342 | 342 × 30 electrical readings | 331 | Check recipe signs, electrical processing and area IDs. |
| Ag–Au–Cu–Pd–Pt | 342 / 342 | 330 / 342 HER | 342 | 12 missing activity IDs. Check wafer copies. |
| Ag–Au–Pd–Pt–Ru | 342 / 342 | 340 / 342 HER | 342 | 2 missing activity IDs. Check wafer copies. |
| Ir–Pd–Pt–Rh–Ru | 342 / 342 | 338 / 342 HER | 342 | 4 missing activity IDs. Check wafer copies. |

Every library has 342 measurement areas. At 32 attempts that leaves a much less exhausted pool than a 44-site search. Library size cannot establish how many distinct optimal sites exist or how easily composition alone can locate them. The four studies should be kept separate.

### Electrical properties and diffraction

**[Marx et al., La–Co–Ni oxide films, public release](https://doi.org/10.5281/zenodo.15754300)** · [Methods](https://arxiv.org/abs/2509.12946) · [Wafer registry](https://db.mdi.ruhr-uni-bochum.de/object/241106-k3-1-106937)

The public EDX metal-fraction table and room-temperature HTTS file identify object 10669. The 342 unique x,y pairs match in the same order as the HTTS coordinate table. The four-probe file has 10,260 time-stamped rows, 30 consecutive rows per point. All 342 diffractograms in the XY folder carry the 10669 identifier and consecutive indices from 000 to 341. Every pattern has 6,953 finite bins on a common ascending angular grid and nonconstant intensity. The working mapping is measurement-area number to zero-based coordinate index. Confirm grid orientation and the instrument convention independently before an allocation. The study describes one common 342-area layout. No per-file XY translation is inferred from spectral similarity.

The three composition coordinates are Co, Ni and La atomic percentages normalized to the metals. Oxygen is not measured for every site. 11 reported vectors have a negative component. Preserve the original values. An eligibility screen using only complete nonnegative cation recipes leaves **331 distinct provisional keys**. At one percentage point the count is 296. These are sensitivity counts, not a claim of synthesis precision. Do not clip negative values to zero or use conductivity to determine recipe identity.

The primary scientific question would be whether using a paid site's XRD improves the best conductivity found by purchase 32. First recover the intended physical convention. The instrument has 1,442 nonpositive resistance rows and 7 sites with no positive reading. These could include instrument or contact failures. The paper describes resistivity as calculated from four-point resistance and an estimated film thickness. Check the current protocol, thickness, sign, units, instrument limits and acquisition blocks before any transformation. Repeated instrument readings at one site do not establish independent synthesis or confirmation. Never turn an invalid return into an apparent optimum by taking absolute values or inverting it. Within a locked eligible composition roster, an invalid electrical reading still costs one composition. Track its status. Do not use response availability to form a recipe shortlist.

**Keep the electrical endpoint separate from the oxygen-evolution files.** The archive's electrochemical filenames refer to 10671. [That registry object](https://db.mdi.ruhr-uni-bochum.de/object/241108-k3-1-108674) is a different deposition from 10669. A label describing the overall chemical system is insufficient to join them.

### Three five-element alloy libraries

**[Pukhareva et al., public release](https://doi.org/10.5281/zenodo.17525327)** · [Experimental methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12884461/)

Composition, coordinates and one diffraction column per site share the 342 one-based measurement-area IDs within each chemical system. XRD is the published background-subtracted intensity against 2θ in degrees. The endpoint is recorded HER current density at −0.2 V vs RHE in acid. Keep the units and cathodic sign convention of the original experiment. Compare within each spread. Check that current normalization and copy registration are recoverable. No measured property is replaced by a synthetic value. Never give a search the predicted whole-library XPS file. The paper states that its surface-composition model used a full map, which violates P5's paid-input rule for that channel.

The paper describes different sample copies and deposition sequences, a different amplifier range for the Cu library, averaging multiple voltammograms within a site and rejection of some records. Check the exact EDX/XRD/HER copy associations in Table S2 and any registration evidence. A matching site ID is a file join. It does not prove that the same physical specimen was scanned. The assay counts are published averages, not independent site confirmation histories. The application here is a fixed-library first-available-response replay only if that change of endpoint and missing-data interpretation pass v3 review. Keep the missing IDs in each 342-site frame. Charge any attempt at one. Report observed failures separately from undocumented missing records. Never exclude a site using the pattern of missing outcomes.

I would screen Ir–Pd–Pt–Rh–Ru before the Ag spreads for the cleaner within-sequence deposition history. The two Ag libraries provide subsequent shifts in chemistry and copy provenance. This priority uses acquisition metadata. Treat all three as one study when assessing cross-study evidence.

## What would qualify as a test?

1. Recover site orientation, composition precision, same-site timing, failure definitions, units and public coverage under the [archive rules](../RULES.md). An independent reviewer should resolve the original conditions and the separate endpoint conventions without seeing response rankings.
2. Register a matched test with 8 identical starts followed by 24 distinct composition purchases per arm. All new composition attempts cost one, including failures. Characterizations of a paid site have zero marginal composition cost. No spectra on unrevealed sites, hidden responses, prelearned global cluster assignments or fitted whole-pool transformations. Stagger the authorized releases exactly as locked. Keep v3 roles fixed.
3. Compare composition alone with profile-assisted search and a paid-site reassignment control. Keep the CAMEO public Fe–Ga–Pd benchmark separate from the transfer test, including which target and phase prior are used. Score only supported observed endpoints. Withhold confirmation and latent-truth claims where the archive cannot support them. Evaluate the 32-attempt endpoint by library, earlier purchases and tied outcomes before generalizing.
4. Resolve the source-specific blockers before replay and obtain a separate reviewed allocation. This audit collected existing files only. It did not spend any search attempts or create a new v3 role evaluation.

## Receipts

[Public aggregate inventory and checksums](inventory.json) · [Coverage verifier](coverage.py) · [Composition tariff](../scale/composition-price.json) · [Prior simulation amendment](../mechanism/brief.json) · [Earlier measured-data screen](../scale/README.md)

Both releases are CC BY 4.0. Attribute their authors and use the release DOIs. The numerical counts are our file checks. Run `python library-screen/coverage.py` from the root with NumPy and pandas 2 or later, using normal Python assertions. The checker downloads publicly available data, using a private local cache under `.local/library-screen`. Source values are kept out of the report. MD5s come from the specified releases. Complete small files are checked against the published MD5 and hashed with SHA-256. For the large La–Co–Ni–O XRD archive the verifier reads the ZIP directory and diffraction members via byte-range requests, checks each member CRC and size, then locks individual SHA-256s. The remaining detector frames and the entire ZIP digest remain outside this audit. The verifier requires a byte-range-capable connection and fails if the extracted coverage or registered digest changes.
