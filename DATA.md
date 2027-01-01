**Update.** The later [live search](records/archive-search.json) used the database API. [Library 6626 and library 6650](screening.json) were independently reviewed for an [initial-reading-only pilot](EXECUTION.md), now completed. The earlier documentation-only assessment below belongs to the original full-study gate. No library met the independent-repeat gate in this pilot.

**P5 data rule.** V3 may generate clearly labeled synthetic datasets for controlled tests. Every real measurement must already be public and reproducible from its release. No new physical experiments, private observations or simulated replacements for missing measurements. [Researcher amendment](mechanism/brief.json) · [Synthetic study](mechanism/README.md).

# Can this be tested on existing measurements?

**No library has been admitted yet.** V3 identified the type of data it needs before seeing the HTEM documents. A later analyst and reviewer found a plausible archive. They could not verify an eligible cohort from the documentation alone.

[Analyst](records/source-analysis-1.json) · [Independent findings](records/source-review-1.json) · [Search notes](discovery.json) · [Pinned files](metadata.json)

## What is established

The [HTEM database paper](https://www.nature.com/articles/sdata201853) describes spatially resolved experimental measurements on thin-film libraries. The [official examples](https://github.com/NatLabRockies/htem-api-examples/blob/ae90c4d3c7e884ab668f29ca06e1f5a684c5cef7/README.md) describe a library interface with 44 positions, compositional characterization, XRD spectra and electrical measurements from a four-point probe. The [library helper](https://github.com/NatLabRockies/htem-api-examples/blob/ae90c4d3c7e884ab668f29ca06e1f5a684c5cef7/lib/library.py) uses sample IDs. The [sample helper](https://github.com/NatLabRockies/htem-api-examples/blob/ae90c4d3c7e884ab668f29ca06e1f5a684c5cef7/lib/sample.py) offers diffraction angles and intensity arrays.

The three cited code and documentation files were checked at one revision. Only the file contents and field definitions were inspected. No material record or property endpoint was opened. The source screen used a lead from an initial indexed search for thin-film composition spreads, diffraction and electrical conductivity. It did not enumerate or certify all qualifying releases. Nominal capacity of 44 positions does not prove that any 28 can support this protocol.

## First checks for the custodian

Keep outcomes out of the audit packet. Do not expose a full archive or future failure flags to any search policy. The custodian should provide the following release-level receipts.

1. Register search date, repositories queried, terms, DOI or persistent ID, version, license, acquisition costs and exclusions. Deduplicate related releases and split independent libraries by specimen provenance. Keep a release digest and log fetch failures.
2. Join **library, specimen, position and event identifiers** across composition, diffraction and transport. Validate footprints, spatial registration and composition normalization. Keep multiple events distinct. Report unmatched IDs and multiple joins before choosing a pool. A repeated file export cannot establish an independent repeat measurement.
3. Reconcile processing, measurement temperature, thickness, units, detection limits, calibrations, profile grid and quality flags. Sheet resistance alone cannot establish volume conductivity without an appropriate thickness measurement. A scan must have actual measured intensity channels. A phase label or a simulated scan cannot substitute.
4. Supply masked coverage counts for attempted measurements, including failures. Distinguish a missing event from a recorded failed attempt and from a censored value. Audit selective publication. Do not form the candidate set by filtering for favorable measurements. Require **at least 28 distinct selectable sites** under the same protocol.
5. Determine replay tier from the masked schedule. Confirmed-result replay requires independent same-site repeat attempts throughout the pool under comparable conditions. Initial-reading replay can proceed with missing or partial repeats only after the common eligibility checks pass. Lock memberships, tier, exceptions and opaque IDs before inspecting outcomes.
6. Follow the [design's deterministic selection order](records/design-2.json). Rank independent libraries by persistent ID within tier and take at most two, giving fully confirmed libraries priority. Do not select by results. Keep transfer to other materials open if only one qualifies. If none qualify, leave applicability unresolved.

## What the policy can see

Before the search, provide only opaque candidate IDs, composition fractions and allowed fixed-protocol metadata. After a charge, release only the selected site's permitted channels on their scheduled reveal. Keep future availability, masks, failure flags, repeats, hidden profiles, fitted library summaries, unpurchased targets and outcome-derived ordering outside the search. Every policy uses its own paid history.

An initial-only result can show how well a strategy searches a measured library. It cannot demonstrate that the top result would survive an independent remeasurement. Synthetic evidence, even from a realistic simulator, cannot establish experimental utility. No scans, response values, derived spectra, models or third-party library records are included in this repository.
