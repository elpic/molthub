#!/usr/bin/env python3
"""Rewrite root-absolute /molthub/ links in published HTML to page-relative links.

The site is served at the domain root on Vercel and under /molthub/ on the
GitHub Pages backup. Page-relative links resolve the same in both places.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT_ABS = re.compile(r'(href|src)="/molthub(/[^"]*)?"')


def relativize_file(path: Path, root: Path) -> bool:
    rel = path.resolve().relative_to(root.resolve())
    depth = len(rel.parts) - 1
    text = path.read_text(encoding="utf-8")
    if "/molthub" not in text:
        return False

    def repl(match: re.Match[str]) -> str:
        attr, rest = match.group(1), match.group(2) or ""
        target = rest.lstrip("/")
        if depth == 0:
            prefix = "./" if not target else ""
        else:
            prefix = "../" * depth
        return f'{attr}="{prefix}{target}"'

    new = ROOT_ABS.sub(repl, text)
    if new != text:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def relativize_paths(paths: list[Path], root: Path = Path(".")) -> None:
    for path in paths:
        if path.is_file():
            relativize_file(path, root)
