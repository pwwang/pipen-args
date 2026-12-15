# Property tests for pipen-args

These property tests encode general invariants restored by historical bug fixes in this
repository (argument parsing, output overrides, argument dumping, plugin config precedence,
and ProcGroup option handling). Each test is linked to a fix commit in `mapping.json` and
`MAPPING.md`.

## Run

```bash
/home/pwwang/github/pipen-args/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

## Hypothesis settings

Tests use `@given` strategies over empty/unicode/dash-containing keys, nested dicts/lists,
mixed values, and ordered mappings, with `@settings(max_examples=50, deadline=None,
database=None)` (pipeline-loading tests use reduced `max_examples` to stay fast). Tests are
offline and deterministic, use only `tmp_path`, and are order-independent.
