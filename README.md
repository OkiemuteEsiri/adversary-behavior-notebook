# Adversary Behavior Evidence Correlation Notebook

Correlates synthetic purple-team events against bounded detection expectations and distinguishes missing telemetry from missing alerts.

## Problem and scope

An ATT&CK label alone is not proof of detection. A trace of synthetic evidence must match the intended exercise and event window. No real network, endpoints, credentials, executable commands or attack scripts are used.

## What the project demonstrates

Each planned test has a unique test ID, approved window, expected event type and maximum permitted alert delay. Events and alerts are joined by test ID and event evidence reference; mismatched, early, late, and unrelated alerts cannot satisfy the objective. Distinct states reflect missing telemetry, absent alert, delayed alert and timely detection.

## Architecture

```text
Invented local JSON fixture -> strict schema validation -> assessment logic -> deterministic JSON report
                                  |                           |
                                  +------ unit tests ---------+
```

- `src/analysis.py`: domain-specific assessment.
- `src/core.py`: shared fail-closed validation of strings, identities, structures and timestamps.
- `src/cli.py`: bounded local JSON ingestion and deterministic reporting.
- `data/synthetic.json`: reproducible invented scenario.
- `reports/example-output.json`: actual output generated from the fixture.
- `tests/test_analysis.py`: positive, negative, and boundary tests.
- `docs/methodology.md`: input contract, limitations and revalidation.
- `.github/workflows/ci.yml`: least-privilege checks with pinned action commits.

## Run locally

Requires Python 3.12+, no third-party packages or network access.

```bash
python -m unittest discover -s tests -v
python -m src.cli data/synthetic.json
```

The CLI exits 2 on invalid input. A successful assessment does not imply that every control passes; inspect the JSON result. This is an offline engineering demonstration, not production penetration testing.

## Method and limitations

See [methodology](docs/methodology.md) and the [generated sample report](reports/example-output.json). All evidence is fictional; no employer/customer data or live targets are included. Validation of the input is not validation of the real world. Authorization decisions, real evidence and risk acceptance remain human responsibilities.
