# AGENTS.md

Guidance for coding agents working in the CleverCSV repository.

## Required Reading

- **Contributions & PR scope:** Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening issues or pull requests. Prefer opening an issue before submitting an unsolicited PR, keep changes minimal and tied to a concrete reproducible bug, and disclose AI assistance in PR descriptions.
- **Parser, quoting, escaping, or dialect-abstraction changes:** Read [`docs/parser_design.md`](docs/parser_design.md) before modifying `src/cparser.c`, `src/abstraction.c`, `clevercsv/read.py`, `clevercsv/dialect.py`, or parser/reader tests. Several differences between CleverCSV's parser and Python's stdlib `csv` module (such as mid-field quoting and escape character preservation) are intentional and coupled to dialect detection.

## Project Layout

- `clevercsv/`: Python package (dialect detection, reader/writer wrappers, CLI).
- `src/`: C extensions (`cparser.c` for CSV parsing, `abstraction.c` for pattern-score abstraction).
- `tests/test_unit/`: Unit tests.
- `tests/test_integration/`: Dialect detection integration tests.
- `docs/`: Sphinx documentation and design notes.

## Development Commands

- **Rebuild C extensions / editable install:**
  ```bash
  python -m pip install -e .
  ```
  (Re-run after editing `src/cparser.c` or `src/abstraction.c`.)
- **Unit tests:**
  ```bash
  python -m unittest discover -vv ./tests/test_unit
  pytest -ra -m 'not network'
  ```
- **Type checking:**
  ```bash
  ty check --error-on-warning
  ```
