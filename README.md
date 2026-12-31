# Authentication correlation and triage engineering lab

2026-12-31 · Defensive cybersecurity · SOC II / detection engineering · Prepared with AI assistance

## Workplace scenario
A SOC has noisy failed-login alerts. Build an offline correlation that escalates five failures followed by success for the same user/source within five minutes. Evaluate boundary conditions, duplication, and benign explanations before recommending deployment. This is a new standalone lab, not a modification of an earlier project.

## Objectives and acceptance criteria
Produce a reproducible detector, evidence-linked alert, regression tests, tuning proposal, and investigation decision. The provided synthetic positive must yield exactly one alert; below-threshold, expired, other-user, and other-source cases must yield none. Duplicating the input must not duplicate the alert. Reordering different timestamps must preserve results.

## Architecture and prerequisites
Python 3.9+ standard library, terminal, editor. JSONL events -> timezone-aware event-time sorting -> user/source rolling window -> evidence IDs -> analyst review. No packages, credentials, network access, or elevated permissions needed. All identities and addresses are synthetic. This is batch replay, not a streaming SIEM.

## Setup and exercises
```sh
python3 -m unittest -v
python3 detect.py events.jsonl
mkdir -p scratch
cp events.jsonl scratch/experiment.jsonl
python3 detect.py scratch/experiment.jsonl --threshold 6
```
Expected: ten tests pass, baseline emits one alert, threshold six emits an empty list. Actual results are recorded in VALIDATION.md.

1. Reconstruct the five-minute timeline from events.jsonl. Explain why success alone is not proof of compromise.
2. Replay at thresholds 4, 5, and 6. Record alert count and the detection/false-positive tradeoff; do not claim measured production precision from this synthetic dataset.
3. Move success to 12:06 UTC in a disposable copy. Confirm the expired failure prevents reaching the threshold. Compare the inclusive 12:05 boundary.
4. Change only the success user or source. Explain the correlation blind spot if an adversary switches source addresses.
5. Add a synthetic benign sequence representing a user repeatedly mistyping a password before success. The detector should alert: document why the evidence cannot distinguish intent. Propose enrichment using device identity, MFA result, approved automation, or user confirmation without automatic suppression based solely on an IP allowlist.
6. Write scratch/triage.md containing timeline, evidence IDs, alternate hypotheses, missing telemetry, severity rationale, and conditional escalation/containment recommendation. Do not actually disable users or block addresses.
7. Add a regression test for your proposed tuning before altering the rule. Explain false negatives introduced by tuning. Deliver a short interview walkthrough explaining a design decision and a known limitation.

## Operational decisions and limitations
Five failures and 300 seconds are educational tuning choices, not a universal production threshold. Failures are consumed only after an alert. Global event IDs must be unique: conflicting duplicates are not reconciled. Equal-timestamp ordering follows input order; deployments need an explicit tie-break and source ordering guarantees. Late arrivals across batches, distributed sources, password spraying across many users, and durable state are not implemented. Malformed input fails execution rather than silently dropping events. The detector does not implement a real product schema or prove credential compromise.

The related behavioral motivation is described in [MITRE ATT&CK T1110](https://attack.mitre.org/techniques/T1110/), including failure/success correlation. This lab generates no attack traffic and does not attempt password guessing or cryptanalysis.

## Troubleshooting and cleanup
Run from this directory so the JSONL path resolves. Use timezone-bearing ISO timestamps and result values failure/success. Inspect JSON syntax if parsing fails. Remove only scratch when finished; no services or system configuration are created. Keep original evidence and baseline fixtures intact.

## Reflection
What evidence would justify containment? How does NAT affect source grouping? How would you handle late events and global ID collisions? What changes are required before a batch prototype could support reliable production alerting?
