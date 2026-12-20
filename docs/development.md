# Development and testing

## Setup

```sh
python -m venv .venv
. .venv/bin/activate
python -m unittest discover -s tests -v
python -m engineering_maturity --help
```

The runtime uses the Python standard library. The project can also be installed using `python -m pip install -e .`, which needs the declared setuptools build requirement. CI runs the standard-library test suite and CLI help on Python 3.11, 3.12 and 3.13. No live GitHub credentials or model calls are required in tests.

## Test responsibilities

| Suite | Coverage |
|---|---|
| [`tests/test_engine.py`](../tests/test_engine.py) | Pinned public capture, failures and incomplete evidence, relative README links, exact-revision CI, score math, observed maturity/coverage separation, common-cohort and v2 comparison, path caps, prioritization, stale/invalid reviews, date/stage requirements, compatibility, HTML escaping and offline CLI output. |
| [`tests/test_documentation.py`](../tests/test_documentation.py) | ADR index/metadata, local Markdown references, CLI option coverage, canonical documentation policy markers and portable skill parity. |

Run the documentation checks independently with `python -m unittest discover -s tests -p test_documentation.py -v`. These tests catch structural drift; they do not prove semantic accuracy or render Mermaid. Review diagrams against the code and preview them with a Mermaid-capable Markdown viewer when modified.

## Change workflow

1. Make the behavioral change in the appropriate component, adding an offline test of the failure/uncertainty path.
2. Reassess whether an ADR is needed (see [ADR procedure](claude-code.md#adr-procedure)); if the contract changes, update the relevant guide and examples.
3. Review the complete diff against its base, including CLI, profile, report, scoring and privacy boundaries.
4. Run the test suite, then verify the README, docs index and ADR index. Report the documentation impact and any limitations separately.

Do not hand-edit generated snapshots or assessment outputs as a substitute for changing the evaluator. Avoid adding dependencies or broader permissions without an explicit architectural decision.

Risk-based diagnostic and adverse cap tests: [`tests/test_audit.py`](../tests/test_audit.py).
