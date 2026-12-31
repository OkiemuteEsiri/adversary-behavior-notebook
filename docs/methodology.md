# Methodology and trust boundaries

## Assessment objective

An ATT&CK label alone is not proof of detection. A trace of synthetic evidence must match the intended exercise and event window. No real network, endpoints, credentials, executable commands or attack scripts are used.

## Input contract

Expectations describe a synthetic test ID, start/end timestamps, expected event type and maximum latency. Events contain IDs, test labels, kind and timestamp. Alerts reference an event ID and time.

See the exact worked example in `data/synthetic.json`. Object fields are explicit; unknown fields, invalid enumerations, duplicate IDs and malformed values are rejected. The CLI accepts at most 2 MB of local JSON. The output is deterministic and has no external data dependencies.

## Evaluation and revalidation

Each planned test has a unique test ID, approved window, expected event type and maximum permitted alert delay. Events and alerts are joined by test ID and event evidence reference; mismatched, early, late, and unrelated alerts cannot satisfy the objective. Distinct states reflect missing telemetry, absent alert, delayed alert and timely detection.

1. Review the fictional input and run the CLI.
2. Compare the output to the committed example.
3. Change one synthetic control or evidence state and rerun the documented tests.
4. Review remaining gaps with an authorized human owner; record independent verification evidence where applicable.

## Trust boundaries and limitations

- Inputs are local, synthetic data; no network connections, shell commands, deployment or live tests.
- The analysis checks modeled assertions and cannot establish whether a real approval, control, evidence file or remediation is valid.
- IDs are intentionally fictional labels, not sensitive personal data.
- The generated sample is illustrative, not a claim about a real employer or engagement.
- The CLI prints results to stdout; do not enter real credentials or client evidence.
