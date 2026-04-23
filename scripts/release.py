#!/usr/bin/env python3
"""Bump the project version, commit, tag, and push.

Usage:
    python3 scripts/release.py patch [MSG]
    python3 scripts/release.py minor [MSG]
    python3 scripts/release.py major [MSG]

MSG can also be supplied via the MSG environment variable.
The command-line argument takes precedence.
"""

import os
import re
import subprocess
import sys

PYPROJECT = "pyproject.toml"
INIT = "core/__init__.py"


def run(cmd: list) -> None:
    subprocess.run(cmd, check=True)


def current_version() -> str:
    content = open(PYPROJECT).read()
    match = re.search(r'^version = "(.+?)"', content, re.M)
    if not match:
        sys.exit(f"Could not find version in {PYPROJECT}")
    return match.group(1)


def bump(version: str, part: str) -> str:
    major, minor, patch = map(int, version.split("."))
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "major":
        return f"{major + 1}.0.0"
    sys.exit(f"Unknown bump type: {part!r}  (expected: patch / minor / major)")


def update_file(path: str, pattern: str, replacement: str) -> None:
    content = open(path).read()
    new = re.sub(pattern, replacement, content, flags=re.M)
    if new == content:
        sys.exit(f"Pattern not found in {path}: {pattern!r}")
    open(path, "w").write(new)


def check_git() -> None:
    remotes = subprocess.check_output(["git", "remote"]).decode().strip()
    if not remotes:
        sys.exit("No git remote configured.  Run: git remote add origin <url>")

    branch = subprocess.check_output(
        ["git", "symbolic-ref", "--short", "HEAD"]
    ).decode().strip()
    if branch != "main":
        sys.exit(f"Must be on 'main' branch (currently on '{branch}')")

    dirty  = subprocess.run(["git", "diff",           "--quiet"]).returncode
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode
    if dirty or staged:
        sys.exit("Working tree is dirty — commit or stash changes first")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    part = sys.argv[1].lower()
    msg_arg = " ".join(sys.argv[2:]).strip()
    msg_env = os.environ.get("MSG", "").strip()

    check_git()

    old = current_version()
    new = bump(old, part)
    print(f"\n  {old}  ->  {new}\n")

    update_file(PYPROJECT, r'^version = ".*?"',    f'version = "{new}"')
    update_file(INIT,      r'__version__ = ".*?"', f'__version__ = "{new}"')

    msg = msg_arg or msg_env or f"chore: release v{new}"
    run(["git", "add", PYPROJECT, INIT])
    run(["git", "commit", "-m", msg])
    run(["git", "tag", f"v{new}"])
    run(["git", "push"])
    run(["git", "push", "origin", f"v{new}"])

    print(f"  Released v{new}\n")


if __name__ == "__main__":
    main()
