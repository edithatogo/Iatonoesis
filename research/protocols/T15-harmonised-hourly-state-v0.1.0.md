# T15.001 — fixed-cutoff hourly-median state comparison v0.1.0

Refs #16, #19, #57, #63, #75, #76 and the shared evidence owner #72.
This is a retrospective technical benchmark on already exposed public sources.
Freeze this protocol and executable revision before fitting. No clinical,
institutional, independent replication or canonical task acceptance is implied.

## Question and primary contrast

Does the difference between ridge and last-observation absolute error persist
when the recorded-value statistic, admission-relative cutoff, information window,
and development/calibration sample sizes are aligned? The primary descriptive
contrast is ridge minus last-observation MAE in the sixth postcutoff hour, at the
largest common development size and common calibration size, averaged over the
three prespecified development/calibration subsampling seeds. Negative values
favour ridge. This averages losses from separately fitted models, not their
predictions into an ensemble.

Report the two sources separately. Other windows, arms, learning curves and
joint-stratum standardisations are exploratory. All intervals are descriptive,
conditional on fitted models and selected training samples. No p-value,
significance-based model selection or multiplicity-adjusted confirmatory claim
will be made. Reusing exposed source cohorts cannot establish independent
replication, even after this protocol is committed.

## Recorded-value and time alignment

The [2019 organizer paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6964870/)
describes hourly HR summaries as medians. The [2019 data description](
https://physionet.org/content/challenge-2019/1.0.0/) defines ICULOS in hours since
ICU admission and illustrates one-based hour numbering. The [2012 description](
https://physionet.org/content/challenge-2012/1.0.0/) provides elapsed admission
hours/minutes, nonnegative valid values and -1 as missing.

| Component | 2019 published hourly HR | New 2012 projection |
|---|---|---|
| Cutoff | End of first six ICU hour bins | Minute 360 |
| History | Actual ICULOS 1–6 | Median valid HR in [0,60), …, [300,360) |
| First postcutoff hour | ICULOS 7 | Median valid HR in [360,420) |
| Third postcutoff hour | ICULOS 9 | Median valid HR in [480,540) |
| Sixth postcutoff hour | ICULOS 12 | Median valid HR in [660,720) |

This is an explicit hour-bin alignment convention. Exact within-hour 2019
timestamps are unavailable. Keep absent bins missing, retain all valid 2012 HR
observations including tied timestamps, and require at least one observed
history bin and an observed target in that exact target bin. Never shift the
cutoff to a later target, reinterpret the first available rows as hours 1–6, or
use a postcutoff value in a feature. No imputed target or latent physiological
truth is scored. The #57 rolling and #75 first-recording results stay unchanged.

## Source qualification and privacy

2019: reuse #57 hash-ranked positions 128–383 in each cohort (512 records), its
inventory digests and source manifest
`5b6073d8241353b1f56e431b05c68fc544b15b9da2cb9c9ce5ac41686dc7426f`.
Reacquire the earlier 128 records per cohort as well, verify the #49 manifest
`bd1255b21e0a7dcf8be66d469c5057fc91d1520d8eb5c2552d6deefd8d68c9ee`,
and reject exact-byte duplicates across the combined 768-record bounded sample.
Only the newer 512 records enter this experiment. Preserve original A
development/calibration and B test allocation.

2012: reuse #63/#75 A/B archives, exact archive digests and grouped manifest
`7b145302046c277d4d814e2ad7187d10fc377c2ec2ac844e74cb62c53286c7da`.
Keep both members of the one cross-cohort duplicate component quarantined.
Verify retained source counts 3212 development, 787 calibration and 3999 test.
Derive new medians from the same validated raw members, joining only to retained
identities in memory. Existence-based eligible target counts must agree with
#75. Bind new projected inputs and references separately by hashes.

All acquisition is limited to the previously qualified CC-BY-4.0 (2019) and
ODC-By-1.0 (2012) public technical sources. Source records, member identifiers,
individual predictions/losses and fitted weights remain in runner memory.
Export aggregate counts, metrics, model/input/reference/prediction digests,
configuration, environment and static failure diagnostics only.

## Fitting, calibration and learning curves

Reuse the six unchanged classes from `measured_pilot.fit_state` and
`measured_replication.forecast`: mean, last value, AR(1), Kalman, ridge and the
eight-hidden-unit temporal MLP. Refit separately for every source, target window
and planned development sample. Keep their existing hyperparameters and MLP
initialisation seed 7139. The additional seeds below select subjects; they do
not tune the model. Development-only normalisation/fitting and calibration-only
90% conformal residuals are mandatory. All arms score identical eligible test
subjects, with native test sizes preserved.

Before fitting, derive `N` as the smallest eligible development count and `C`
as the smallest eligible calibration count across both sources and all three
windows. Fail if N<10 or C<10. Native runs use all development/calibration
cases. Learning-curve runs use unique sorted sizes
`max(10, floor(N/4)), max(10, floor(N/2)), N`, common C, and seeds
7139, 7140, 7141. Rank eligible subjects deterministically by seed and identity,
without reading targets or errors; keep smaller development subsets nested.
Use the same calibration subset for every learning-curve size within a
source/window/seed. Preserve original partitions and record only subset counts
and digests. The three seeds are subsampling sensitivities on shared tests.

MAE is primary. Retain MSE/RMSE, empirical 90% interval coverage, width and
calibration sizes for each arm/run; a lower error or narrower interval is not
evidence of calibration or clinical safety. A failed/missing arm or invalid
source/calibration fails the experiment; do not substitute a fallback.

## Joint observation strata and uncertainty

Freeze the nine recency × missing-history-bin cells, each axis categorised as
0, 1–2, or ≥3. Retain structural zeros and counts. Suppress all metrics for any
nonempty cell with n<10. If such cells exist, also suppress the largest remaining
cell (deterministic label tie-break), so overall totals cannot recover a single
suppressed cell. Use the same count-derived suppression across arms, training
sizes and seeds for a source/window. Publish no overlapping marginal strata.

For each window and native or largest-matched comparison, retain only available
cells in both sources. Within that support, normalise each source's counts,
average the two distributions with equal source weight, then weight within-cell
paired absolute-loss differences. Report cells, weights, retained denominators
and unavailable support. For matched runs average each cell's paired difference
over all three seeds. These adjustments are descriptive; support may vary by
window and training sizes do not eliminate population differences.

For native and largest-matched seed-averaged ridge-minus-last losses, resample
the union of eligible test identities once per bootstrap draw, carrying each
selected identity's available windows together. Use seed 7139 and 1000 draws.
Report each window and the equally weighted mean of the three window means,
retaining valid-draw counts if a resample lacks a window. This preserves
within-subject covariance across windows and repeated-seed loss averaging.
It does not include training-set or refitting uncertainty. Do not calculate a
between-source confidence interval or claim independence; two sources cannot
estimate a general distribution of environment effects.

## Remaining acceptance boundaries

The official 2019 documentation supports A/B as different hospital systems;
2012 A/B are challenge partitions. Cross-dataset patient linkage is unverified.
2012 excludes stays shorter than 48 hours; 2019 excludes records with fewer than
eight hourly windows and specified early-sepsis presentations. Hourly medians,
common cutoff and equal sample sizes cannot remove those selection differences.
Recorded-target availability selects the scored population; recording propensity
is distinct from clinical need and missing latent HR.

Confirmatory transportability requires independently qualified environments,
identity-overlap assessment, independent targets where applicable, and an
institutional determination. T15.001, T16 and T18.004 remain unaccepted. Send the
exact execution receipt to #16/#19 and the #72 evidence owner; do not create a
competing canonical-plan edit.

## Execution and failure gates

Run test-first boundary/leakage/quarantine/partition/metric tests, the full pinned
Python 3.15.2 repository suite, `iatonoesis validate` and `iatonoesis ready`.
Commit the protocol before any new empirical fit, then execute the dedicated
aggregate-only workflow. Bind actual checkout SHA, command, environment,
source/projection/configuration digests and complete arm statuses. Inspect the
downloaded artifact contents and hashes. Required CI/privacy/community/coverage,
actual protected integration and receiving-main qualification are separate
execution gates; no gate is satisfied by an unobserved setting or skipped run.
