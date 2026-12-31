# P5 · Can diffraction help us find a better conductor sooner?

**Design reviewed · No trials run.** This study asks whether a search can make better choices by using the full characterization signal it earns at measured sites. The research question is broader than this first test.

V3 selected **room-temperature electrical conductivity in thin films** as the quantity to maximize and **measured X-ray diffraction (XRD) profiles** as the additional information. Search policies know the candidate compositions. A policy learns a site's conductivity only after committing to that site. Only arms paying for diffraction can use its measured profile. No laboratory access is required.

[Starting question](goal.json) · [V3 intake](records/intake.json) · [Reviewed protocol](PROTOCOL.md) · [Archive eligibility](DATA.md) · [Role lock](roles.lock.json)

## What could change the next choice?

Imagine buying diffraction scans for two nearby compositions. If they look very different, one policy gives extra priority to places where the structural assignment is uncertain. Another asks whether seeing the diffraction profile changes its predictions about conductivity. V3 proposes testing the ideas separately and together.

| Question | How v3 would answer it |
|---|---|
| Did the new input help find a better material? | Compare the combined search with composition alone using the same starts and budget. |
| Did correctly matching a scan to its site matter? | Repeat each characterization method with the same paid profiles attached to different paid sites within a fixed release block. |
| Did the prediction model actually change the next decision? | Recalculate the ranking on the identical history with the link between conductivity and scan scores switched off. Log the change before seeing the next measurement. |
| Is structure worth paying extra for? | Repeat with an additional credit per diffraction profile. Give the baseline the extra composition choices that buys. |

The primary endpoint is **the best independently repeated conductivity in S/cm by 30 credits**. A high first reading alone cannot win that comparison. Libraries that lack repeats can still support a separate, exploratory first-reading comparison.

## What v3 started with

This repository starts with a new root commit. The intake role received the [researcher's goal and constraints](goal.json). V3 received two methodology readings, no earlier P5 findings and no chosen optimizer, property or material library. The [source packet](sources.json) contains method summaries of [CAMEO](https://doi.org/10.1038/s41467-020-19597-w) and [PIMA](https://arxiv.org/abs/2202.03242). The literature agent accurately recorded its [limited access](records/reading.json).

CAMEO motivates using phase information in a property search. PIMA motivates looking for information shared between high-dimensional observations and response channels. V3 proposed a lightweight test of that idea with a multi-output Gaussian process. It differs from training the original multimodal autoencoder. Neither paper establishes the outcome of this proposed comparison.

The designer chose the material problem before the experimental source check. The locked reviewer [requested four revisions](records/review-1.json). The [second design](records/design-2.json) passed [review](records/review-2.json). Two further roles assessed an experimental archive using documentation only. Eight calls used one role lock. No earlier campaign files, fitted models, experiment outcomes, policy rankings or private credentials are study inputs.

## Where the study stands

| Stage | Status | What would change it |
|---|---|---|
| Controlled mechanism tests | Five synthetic cases specified. No profiles or targets generated. | Establish that the proposed generated maps are permitted for this study, or identify pre-existing fixtures supporting the same interventions. Validate the cases before use. |
| Experimental replay | HTEM is a candidate. No library has passed the masked eligibility check. | Verify at least 28 selectable sites with matched experimental channels, provenance, comparability and documented attempts. Confirm independent repeats separately. |
| Search performance | No acquisitions, fits, learning updates or comparisons have been run. | Lock the evaluator, records, policy implementations, budget and eligibility before starting a replay. |

The most informative next artifact is a **masked site inventory** with acquisition events, specimen joins and repeat coverage. The [screening instructions](DATA.md) separate what an auditor may check from what a policy may observe. There is no result yet about whether structural characterization improves search.

## Check the handoffs

Run from this checkout with Python 3.11 or newer.

~~~bash
python verify.py
python metadata.py --check
~~~

The first command checks the role and answer hashes, review sequence and zero measurement allocation offline. The second rechecks three public documentation files at a pinned revision. On the original machine with the compatible v3 environment, `python verify.py --receipts` also reconstructs each input using the installed schemas and checks the receipts without invoking a model.

[Runner](plan.py) · [Factory provenance](factory.json) · [Methods available to the designer](capabilities.json) · [Documentation screen](screen.py) · [Verification](verify.py)

The runner is for planning. With the pinned factory environment installed, `python plan.py design` runs the intake, document review and independent design cycle. `python plan.py screen` requires the reviewed design referenced by the supplied discovery packet. Reproduce live calls in a separate clean copy with a fresh output directory and an identical lock. Model responses can differ. The public packets preserve the reviewed instance. Private execution receipts stay outside Git.
