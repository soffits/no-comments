#!/usr/bin/env python3
"""Fail on code comments in the tracked files of a Git checkout."""
import os
import shlex
import subprocess
import sys
from pathlib import Path

RULES = Path(__file__).resolve().parent / "sgconfig.yml"
SUFFIXES = {".py", ".pyi", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".tsx",
            ".sh", ".bash", ".css", ".html", ".svelte", ".astro", ".yml", ".yaml"}
VENDORED = {"dist", "vendor", "node_modules", "third_party"}
ATTRIBUTES = ("linguist-generated", "linguist-vendored")


def git(root, *args, data=None):
    return subprocess.run(["git", "-C", str(root), *args], input=data, check=True, capture_output=True).stdout


def marked(root, paths):
    fields = git(root, "check-attr", "-z", "--stdin", *ATTRIBUTES, data=b"\0".join(paths)).split(b"\0")
    return {fields[i] for i in range(0, len(fields) - 2, 3) if fields[i + 2] not in (b"unspecified", b"unset", b"false")}


def checked_files(root):
    tracked = [p for p in git(root, "ls-files", "-z").split(b"\0") if p]
    skip = marked(root, tracked)
    out = []
    for raw in tracked:
        path = Path(os.fsdecode(raw))
        if raw in skip or path.suffix not in SUFFIXES or VENDORED.intersection(path.parts[:-1]):
            continue
        if (Path(root) / path).is_file() and not (Path(root) / path).is_symlink():
            out.append(str(path))
    return out


def main(argv):
    root = Path(argv[1] if len(argv) > 1 else ".")
    files = checked_files(root)
    scan = shlex.split(os.environ.get("AST_GREP", "ast-grep")) + ["scan", "--config", str(RULES), "--no-ignore", "hidden"]
    if os.environ.get("GITHUB_ACTIONS"):
        scan += ["--format", "github"]
    failed = False
    for start in range(0, len(files), 500):
        failed |= subprocess.run([*scan, *files[start:start + 500]], cwd=root).returncode != 0
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
