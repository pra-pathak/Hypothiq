# Data register and permission gate

Only synthetic DemoCart v1 is admitted. No public benchmark, customer export or personal data was fetched. All external sources have analysis, training, redistribution and model-provider access denied pending owner review of provenance, license, purpose, assignment, sampling, retention, deletion and permitted uses. Record each permission independently. Public visibility grants no approval.

Run make seed-demo. Each CSV in data/synthetic has a matching JSON in data/manifests with SHA-256 over UTF-8 LF bytes. Fictional collected_at is the last assignment plus seven days. The seed is 42 per scenario with Python 3.12, 1,000 assigned users and no exclusions. Shuffle fixed arm counts before generating outcomes. This design fixes counts for regression tests and cannot calibrate the sampling distribution of SRM.

| Fixture | Assigned A/B | Conversion probability A/B | Deliberate condition |
| --- | --- | --- | --- |
| aa | 500/500 | 10% / 10% | Null effect |
| ab | 500/500 | 10% / 11% | +1 percentage point input |
| srm | 600/400 | 10% / 11% | Allocation differs from 50/50 |
| missing | 500/500 | 10% / 11% | First 50 B users have only three days of observation |

unit_id is fictional and unique within a file. variant is assigned arm. assigned_at and outcome_observed_through are UTC timestamps. converted records a purchase within seven days. outcome_value is 150 fictional units per purchase, zero otherwise. guardrail_error is an independent binary error indicator with probability 2%. pre_value is a simulated integer from 0 to 99 and device_at_assignment is mobile or desktop. Missing follow-up leaves all three outcome fields blank. Never impute zero. Refunds are outside this initial fixture.

Simulation truth lives in evaluation_only metadata and must stay out of features. Generated files may be analyzed, trained on or exported as fictional data. No external LLM use. Treat changed generation rules as a new version.

## Workspace simulator v2

The interactive simulator is distinct from the four v1 files. It shuffles fixed arm counts at the planned ratio and assigns one synthetic unit per minute from a fictional UTC origin. Binary benefit defaults to a signed four-point input change, clipped to valid rates. Continuous outcomes use a Gaussian pre-value and noise. The evaluation metadata includes scenario, seed, count and actual input effect. The filtered scenario deliberately withholds eligibility attestation. It does not simulate real user exclusions.

Only the fictional unit schema is accepted. The uploader must explicitly confirm synthetic permissions. The API cannot independently prove this attestation. Do not supply private data. The default upload uses an empty mapping. A mapping such as {"unit_id":"visitor"} identifies a renamed column. Only allowlisted fields enter the snapshot. Workspace snapshots are local until owner deletion. There is no automatic retention scheduler. Offline uplift and calibration reports are independent generated aggregates.
