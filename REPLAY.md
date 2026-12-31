# Execution and verification

## Evidence boundary

This is a replay of **experimental data**. Every query consumes a recorded HTEM value or channel from an existing specimen. The worker simulated the order in which information was made available. It did no physical synthesis, new measurement, synthetic target generation or model fine-tuning. V3 analyses and controller evaluations have different units of work.

1. The v3 literature role screened the [new public source packet](archive-search.json) with search outside that packet disabled. The [candidate assessment](records/archive-search.json) qualifies documentation, not rows. A separate custodian queried the live official HTEM API index and numerical accessions. [Masked review](records/eligibility-review-1.json)
2. [Custodian](custodian.py) resolved complete 44-site pools, kept raw archives outside Git and emitted [selection receipts](screening.json). [Release adapter](lock_pool.py) checked joins and conversions, normalized composition and generated the one-time input in ignored storage. The script maps IDs by hash, preserving the original source ordering only in the private join table. The service and acquisition policy are separate in-process software interfaces rather than security-isolated user accounts. Data access was audited by code and event checks.
3. The [pilot amendment](EXECUTION.md) restricts scope to the initial-reading census of the two selected archives. The original confirmation requirement stays separate. [Input digests and job](execution.json) name the worker script, arrays, plan, source screen and exact version of the handoff. The code and custodian were frozen locally before job submission. This is a project receipt, not an independent timestamped preregistration.
4. The factory’s Locust Python runner staged the exact single-core package using an existing approved Slurm profile. It bundled one executable script and a sealed numeric archive. No live provider was available to the numerical policy. The [custody receipt](outcomes/custody.json) records the job and returned digests. Job approval files, SSH profile, workspace paths, raw API responses, worker identities and full unpublished archives are outside this Git repository.
5. [Independent scoring](analyze.py) replayed all action IDs against purchased samples, recomputed the two nominations per campaign against the committed library, verified every candidate mask, rank first maximum, total charge, immutable assignment, withheld-scan timing and start pair. All 7,840 adaptive decisions passed. The sealed raw inputs stayed at the custodian boundary, with numerical worker access limited by the policy interface. The deterministic Gaussian-process controller fits models inside a search. The human did not pick speculative new settings after seeing scores.
6. The [v3 analyst](records/results-analysis-1.json) and [independent analyst reviewer](records/results-review-1.json) received an [aggregate packet](outcomes/packet.json), the frozen method and the public evidence context. No raw hidden candidate labels appear in that handoff. The [same-history check](history_check.py) addresses a subsequent reviewer question and is explicitly post hoc. Its evidence was added after the role decision.
7. The [hosted tracker adapter](publish.py) stages 4 remote series, with metrics for all seven arms, 21 paired comparisons per price and paired diagnostics. It writes a verified receipt after remote readback. Reporting is independent of search. It can be retried without another optimization. No other destination is substituted on a failure.

## Public verification

~~~bash
python verify.py
python public_check.py
~~~

The first command inspects all 13 locked v3 role outputs. The second checks the protocol seals, ledger, candidate counts and all 84 library-price paired contrasts using the public 560-trajectory summary. The public log uses trajectory digests to link to a private ledger. It contains the purchased-best summaries, not individual diffraction traces or every hidden library response. Neither offline check launches a provider or a Slurm job. With the pinned factory and local receipts installed, the offline validator additionally reconstructs all role inputs.

~~~bash
python verify.py --receipts
~~~

## Re-run from an authenticated project workstation

Use a separate checkout with NumPy and the pinned v3 environment. HTEM's live index can change. Replay on an exact custodial mirror where available. Compare all digests against the [snapshot](screening.json) before allowing any new run. Different HTTP bytes, package versions or archive ordering can require a new snapshot. A mismatched release is a new study. There are no outcome-based replacements. Do not inspect released property data to decide which library to run.

~~~bash
python custodian.py
python lock_pool.py
~~~

Both commands are idempotent only when the recorded snapshot matches. The latter reconstructs the input and manifest under the ignored run folder. Select the user-configured Locust profile, review the exact resource request, use the existing factory approval route, and submit that manifest to the v3 runner. The registered program requires NumPy and Python. The archive is an input to the sealed service, never an agent document. With the original receipt and two compressed outputs collected under the job folder, run the following in order.

~~~bash
python analyze.py
python outcome_checks.py
python history_check.py
python public_check.py
python plot.py
~~~

The collector retains the per-candidate ranking matrices for the original run. For a new hardware replay an independent controller audit must reconcile any changed receipt before treating it as an exact reproduction. Differences due to compression time stamps are distinct from policy disagreement.

## How to read the files

- [starts.csv](outcomes/starts.csv) gives a row per arm, start, library and price. Eight compositions are shared per start. First values and maxima are properties of *paid* sites. The two confirmation slots are charged only if genuine repeats exist.
- [paired.csv](outcomes/paired.csv) reports positive differences as wins for the first named arm. The suffix `_shift` disrupts correct scan linkage. Win, tie, loss and mean intervals use whole-start resampling. Treat the 20 paired starts as repetitions of a search on a particular library.
- [extra-minus-bundle.csv](outcomes/extra-minus-bundle.csv) compares purchasing power within arm. The directional change is constrained by prefix truncation and maximum scoring. No causal claim on actual scan prices follows.
- [mechanisms.csv](outcomes/mechanisms.csv) includes prediction errors only on sites that were actually selected. The covariance-disabled score is recomputed with target scaling, other variances, paid observations and boundary bonuses held constant. It retains the fitted marginal target variance. This differs from the full C policy, which uses fixed unit prior variance. The per-site alternatives did not initiate new searches.
- [Evidence](outcomes/packet.json) includes the original analysis pairing. A cost-adjusted improvement in a new series requires genuinely affordable acquisitions, new independent evidence and confirmation data. The present evidence establishes within-library decision performance only.
