# Contributing to CleverCSV

Thank you for your interest in contributing to CleverCSV! All contributors are
expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Before opening a pull request

CleverCSV is maintained in spare time, so keeping review overhead low matters a
lot:

- **Open an issue first** for new features, behavioral changes, or bugs found
  through static analysis / code audits. Unsolicited pull requests (especially
  for minor or hypothetical edge cases) may be closed without review.
- **Check [`docs/parser_design.md`](docs/parser_design.md)** before proposing
  changes to `src/cparser.c`, `src/abstraction.c`, `clevercsv/read.py`, or
  `clevercsv/dialect.py`. Several differences between CleverCSV and Python's
  standard-library `csv` module (such as mid-field quoting and escape character
  preservation) are intentional and coupled to dialect detection.
- **Keep PRs small and focused** on a single issue, with minimal diffs and unit
  tests covering the change.

## AI-assisted contributions

AI coding tools can be useful for investigating bugs and drafting tests, and
well-scoped contributions are welcome under the following rules:

1. **Disclose AI use** in the pull request description.
2. **Own the change:** You must personally read, understand, and verify every
   line you submit. Please do not submit unreviewed agent output or automated
   drive-by PRs.
3. **Focus on real bugs:** Explain the concrete, reproducible problem rather
   than submitting speculative edge-case tweaks or stylistic refactors.
4. **Expect lightweight review:** Small, clearly correct fixes may be merged as
   is; PRs requiring multiple rounds of iteration on low-impact changes may be
   closed rather than reviewed back-and-forth.

## Development setup

Install the package in editable mode with development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Re-run `python -m pip install -e .` whenever you modify C extension code in
`src/cparser.c` or `src/abstraction.c`.

## Running checks

Before submitting a PR, please run the test suite, type checker, and
linters/formatters:

```bash
# Unit tests
python -m unittest discover -vv ./tests/test_unit
pytest -ra -m 'not network'

# Type checks
ty check --error-on-warning

# Formatting & linting (configured in pyproject.toml and .pre-commit-config.yaml)
black --check .
isort --check .
ruff check .
```
