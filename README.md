# UI DOM Audit

**Catch broken DOM IDs and dead inline event handlers before they turn into silent bugs.** Point this tiny, zero-dependency Python checker at one HTML file, and it verifies every `getElementById` target, every inline handler function, and any stray `undefined` text.

It checks three common mistakes:

1. `document.getElementById(...)` calls that point to an `id` that does not exist in the HTML.
2. Inline event handlers such as `onclick="save()"` that call a function not defined in the same file.
3. Stray literal `undefined` text in the HTML or inline script.

It uses only the Python standard library. No install step is needed.

## Requirements

- Python 3.9 or newer

## Usage

```bash
python ui_audit.py path/to/index.html
```

Example output for a clean file:

```
File: index.html
Unique called IDs   : 2
DOM IDs found       : 3
Missing IDs in DOM  : none
Event handlers used : 1
Missing functions   : none
OK: no stray 'undefined' text found.
RESULT: PASS
```

Example output for a file with problems:

```
File: broken.html
Unique called IDs   : 2
DOM IDs found       : 1
Missing IDs in DOM  : ['missingId']
Event handlers used : 1
Missing functions   : ['notDefined']
WARN: file contains the literal text 'undefined'.
RESULT: FAIL
```

## Exit codes

| Code | Meaning |
|---|---|
| `0` | No missing IDs and no missing handler functions |
| `1` | At least one missing ID or missing handler function |
| `2` | Input file is missing or cannot be read |

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Limits

- This is a regex-based static check. It does not run JavaScript or build a real DOM.
- Scripts loaded from external files are not scanned. Only the given HTML file is read.
- Dynamically created elements and IDs built at runtime are not detected.
- The `undefined` check is a simple text search. It can report a match in a comment or a quoted string.

## License

MIT. See `LICENSE`.
