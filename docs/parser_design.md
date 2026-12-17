# CleverCSV Parser Design Notes

CleverCSV implements its own CSV parser in C (`src/cparser.c`) rather than 
delegating reading to Python's stdlib `_csv` module. The parser is an LL(2) 
finite-state machine derived from CPython's `_csv.c`, with several 
**intentional differences** designed to handle messy real-world CSV files and 
align with CleverCSV's dialect detection.

Before changing parser state transitions or quoting/escaping behavior, review 
these design choices and their corresponding tests.

## 1. Mid-field quoting (`IN_FIELD` -> `IN_QUOTED_FIELD`)

### Behavior

When `quotechar` is set (non-empty), encountering `quotechar` in the 
`IN_FIELD` state appends the character to the field buffer and transitions to 
`IN_QUOTED_FIELD` (`src/cparser.c`).

- **With `quotechar='"'`:** Mid-field quotes open a quoted span in which 
  delimiters and newlines are treated as part of the field until a closing 
  `quotechar` (or EOF). For example:
  - `'A"B\nB"C\nD"E"F\nG'` parses as `[['A"B\nB"C'], ['D"E"F'], ['G']]`.
  - `'a,b,c"d,e\n'` parses as `[['a', 'b', 'c"d,e\n']]`.

- **With `quotechar=""` (or `None`):** `self->quotechar` is `'\0'`, so `"` is 
  treated purely as literal data and rows terminate at newlines:
  - `'a,b,c"d,e\n'` parses as `[['a', 'b', 'c"d', 'e']]`.

### Outer quote stripping

Quotes are **only stripped** in `parse_save_field()` when a field both starts 
and ends with `quotechar` (or starts with `quotechar` for a trailing unclosed 
field at EOF in non-strict mode). Partially quoted fields keep their quote 
characters intact:

- `'a,"ab"c,d'` parses as `[['a', '"ab"c', 'd']]` (whereas Python's stdlib 
  `csv` strips the quotes and returns `[['a', 'abc', 'd']]`).

### Historical rationale
This behavior is intentional and dates back to CleverCSV's initial parser:

1. **`47853db`:** The original Python parser was written to handle *"quotes 
   that start inside a cell"* while only stripping quotes when they occur at 
   both the start and end of a cell.
2. **`36291f1`:** When adopting CPython's FSM structure, the `IN_FIELD -> 
   IN_QUOTED_FIELD` transition on `quotechar` was deliberately added 
   (diverging from CPython's `_csv.c`, where `IN_FIELD` treats `quotechar` as 
   a regular character) to preserve mid-field quoting.
3. **`7c7a81d`:** The FSM was ported directly to `src/cparser.c` with this 
   transition intact.

### Consistency with dialect detection (`src/abstraction.c`)

Pattern-score abstraction in `src/abstraction.c` (`c_merge_with_quotechar`) 
follows the same model: any unescaped `quotechar` toggles `in_quotes`, 
regardless of whether it appears at the start of a field. This is also how 
dialect detection penalizes `quotechar='"'` on files containing stray quotes 
and selects `quotechar=""` instead.

Changing `IN_FIELD` in `src/cparser.c` without considering `src/abstraction.c` 
would create a divergence between how dialect detection scores a dialect and 
how the parser reads the file.

### Trade-off

In Python's stdlib `csv` (and RFC 4180), a quoted field can only start at 
`START_FIELD`, so a stray `"` inside an unquoted field (e.g. `1"2` or an 
inches mark `5"`) is treated as literal data even when `quotechar='"'`.

In CleverCSV, if `quotechar='"'` is specified and an unquoted field contains 
an unclosed `"`, the parser enters `IN_QUOTED_FIELD` and consumes subsequent 
delimiters and newlines until the next `"` or EOF (or raises `clevercsv.Error` 
when `strict=True`). If `"` is not used as a quote character in the file, set 
`quotechar=""` in the dialect (which CleverCSV's dialect detector will 
typically infer automatically).

## 2. Other intentional differences from stdlib `csv`

- **Automatic double-quote handling (LL(2)):** `src/cparser.c` uses one 
  character of lookahead (`u`, `v`) in `IN_QUOTED_FIELD` to recognize doubled 
  quote characters without requiring a `doublequote` parameter on 
  `SimpleDialect`.

- **Escape character preservation:** In `ESCAPED_CHAR` and 
  `ESCAPE_IN_QUOTED_FIELD`, `escapechar` is only consumed when it precedes 
  `delimiter`, `quotechar`, `escapechar`, or `\0`. Otherwise the escape 
  character is kept in the output (e.g. `a,\b,c` with `escapechar="\\"` yields 
  `['a', '\\b', 'c']`.

- **`return_quoted` flag:** `cparser.Parser` supports returning `(value, 
  is_quoted)` tuples per cell for use by CleverCSV's type detector 
  (`clevercsv/detect_type.py`).
