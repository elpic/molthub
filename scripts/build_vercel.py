#!/usr/bin/env python3
"""Build the static site for Vercel into dist/.

The repo is a plain static site plus a GitHub Pages Jekyll configuration.
This script mirrors the published files without pulling in the skill pack,
protocol, scripts, or templates.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"

ROOT_FILES = [
    "index.html",
    "install.sh",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "og.png",
    "favicon.svg",
    "404.html",
]

PUBLIC_DIRS = [
    "assets",
    "docs",
    "agent-skills",
    "ai-agent-skills",
    "self-evolving-agent-skills",
]

SKIP_DIRS = {
    ".git",
    ".github",
    "assets",
    "docs",
    "agent-skills",
    "ai-agent-skills",
    "self-evolving-agent-skills",
    "skills",
    "commands",
    "protocol",
    "evals",
    "findability",
    "scripts",
    "tests",
    "plugins",
    "dist",
    "_site",
    "journal",
}


def copy_tree(src: Path, dest: Path) -> None:
    def ignore(directory: str, names: list[str]) -> set[str]:
        ignored: set[str] = set()
        for name in names:
            if name in {"__pycache__", ".DS_Store"}:
                ignored.add(name)
            elif "template" in name and name.endswith(".html"):
                ignored.add(name)
        return ignored

    shutil.copytree(src, dest, ignore=ignore)


def latest_tag() -> str | None:
    """Return the newest release tag, falling back to ls-remote without tags."""
    try:
        tag = subprocess.check_output(
            ["git", "describe", "--tags", "--abbrev=0"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if tag:
            return tag
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    try:
        out = subprocess.check_output(
            ["git", "ls-remote", "--tags", "--refs", "https://github.com/elpic/molthub.git"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=30,
        )
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return None
    tags: list[str] = []
    for line in out.splitlines():
        _, _, ref = line.partition("refs/tags/")
        if re.fullmatch(r"v\d+\.\d+\.\d+", ref):
            tags.append(ref)
    if not tags:
        return None
    tags.sort(key=lambda t: tuple(int(part) for part in t[1:].split(".")))
    return tags[-1]


def inject_version(path: Path) -> None:
    """Inject the latest release tag into the version badges."""
    tag = latest_tag()
    if not tag:
        return
    text = path.read_text(encoding="utf-8")
    new, count = re.subn(r"v\d+\.\d+\.\d+(?:[-.][0-9A-Za-z.-]+)?", tag, text)
    if count:
        path.write_text(new, encoding="utf-8")
        print(f"injected {tag} into {count} badge(s)")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for name in ROOT_FILES:
        src = ROOT / name
        if not src.exists():
            raise SystemExit(f"missing required file: {name}")
        dest = OUT / name
        shutil.copy2(src, dest)
    (OUT / "install.sh").chmod(0o755)

    for name in PUBLIC_DIRS:
        src = ROOT / name
        if src.is_dir():
            copy_tree(src, OUT / name)

    # Future findability guide directories live at the repo root as <slug>/index.html.
    for entry in ROOT.iterdir():
        if (
            entry.is_dir()
            and entry.name not in SKIP_DIRS
            and not entry.name.startswith(".")
            and (entry / "index.html").is_file()
        ):
            copy_tree(entry, OUT / entry.name)

    inject_version(OUT / "index.html")
    count = sum(1 for path in OUT.rglob("*") if path.is_file())
    print(f"Built Vercel static site: {count} files in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
