#!/usr/bin/env python3
"""Static checks for HTML files: DOM IDs, inline event handlers, and stray undefined text."""

import argparse
import re
import sys
from pathlib import Path

ID_CALL_RE = re.compile(
    r"""document\.getElementById\(\s*['"]([a-zA-Z0-9_-]+)['"]\s*\)"""
)
DOM_ID_RE = re.compile(r"""\bid\s*=\s*["']([a-zA-Z0-9_-]+)["']""")
EVENT_CALL_RE = re.compile(r"""\bon[a-z]+\s*=\s*["']([a-zA-Z0-9_]+)\(""")
FUNC_DECL_RE = re.compile(r"""\bfunction\s+([a-zA-Z0-9_]+)\s*\(""")
FUNC_ARROW_RE = re.compile(
    r"""(?:const|let|var)\s+([a-zA-Z0-9_]+)\s*=\s*(?:async\s+)?"""
    r"""(?:\([^)]*\)|[a-zA-Z0-9_]+)\s*=>"""
)
FUNC_EXPR_RE = re.compile(
    r"""(?:const|let|var)\s+([a-zA-Z0-9_]+)\s*=\s*(?:async\s+)?function\b"""
)


def analyze(html: str) -> dict:
    called_ids = sorted(set(ID_CALL_RE.findall(html)))
    dom_ids = set(DOM_ID_RE.findall(html))
    missing_ids = [i for i in called_ids if i not in dom_ids]

    event_calls = sorted(set(EVENT_CALL_RE.findall(html)))
    defined_funcs = set(FUNC_DECL_RE.findall(html))
    defined_funcs.update(FUNC_ARROW_RE.findall(html))
    defined_funcs.update(FUNC_EXPR_RE.findall(html))
    missing_funcs = [fn for fn in event_calls if fn not in defined_funcs]

    return {
        "called_ids": called_ids,
        "dom_ids": sorted(dom_ids),
        "missing_ids": missing_ids,
        "event_calls": event_calls,
        "defined_funcs": sorted(defined_funcs),
        "missing_funcs": missing_funcs,
        "has_undefined_literal": "undefined" in html,
    }


def print_report(html_path: Path, result: dict) -> None:
    print(f"File: {html_path}")
    print(f"Unique called IDs   : {len(result['called_ids'])}")
    print(f"DOM IDs found       : {len(result['dom_ids'])}")
    print(f"Missing IDs in DOM  : {result['missing_ids'] or 'none'}")
    print(f"Event handlers used : {len(result['event_calls'])}")
    print(f"Missing functions   : {result['missing_funcs'] or 'none'}")
    if result["has_undefined_literal"]:
        print("WARN: file contains the literal text 'undefined'.")
    else:
        print("OK: no stray 'undefined' text found.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Static checks for HTML DOM IDs and inline event handlers."
    )
    parser.add_argument("html", type=Path, help="Path to the HTML file to check.")
    args = parser.parse_args(argv)

    path = args.html
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2
    try:
        html = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"Error: cannot read {path}: {exc}", file=sys.stderr)
        return 2

    result = analyze(html)
    print_report(path, result)

    has_errors = bool(result["missing_ids"] or result["missing_funcs"])
    if has_errors:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
