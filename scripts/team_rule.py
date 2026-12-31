#!/usr/bin/env python3
"""Stop hook: Shelf uses only Python's standard library in shelf/ and tests/."""
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK_DIRS = [ROOT / "shelf", ROOT / "tests"]
STDLIB = set(getattr(sys, "stdlib_module_names", ()))
STDLIB.update(sys.builtin_module_names)

WHY = (
    "The book club runs Shelf on the public library's computers. "
    "They have Python 3.10, but no pip and no internet: Marta copies "
    "the folder over on a USB stick and runs the tests there before "
    "each club night. One import from outside the standard library "
    "and nobody at the club can open their list."
)
FIX = (
    "Use what the standard library already has, like csv, json or datetime. "
    "If it really thinks it needs a package, it stops and names the package and why in the pull request. It never installs anything. No exceptions in shelf/ or tests/."
    "If you really need a package, stop and name it and why in the pull request. "
    "Never install anything. No exceptions in shelf/ or tests/."
)

def is_local(mod):
    return (
        (ROOT / f"{mod}.py").exists()
        or (ROOT / mod).is_dir()
        or (ROOT / "shelf" / f"{mod}.py").exists()
        or (ROOT / "shelf" / mod).is_dir()
        or (ROOT / "shelf" / "commands" / f"{mod}.py").exists()
    )

problems = []
for base in CHECK_DIRS:
    if not base.exists():
        continue
    for path in sorted(base.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            problems.append((path, exc.lineno or 1, f"syntax error: {exc.msg}"))
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [node.module.split(".")[0]]
            for mod in mods:
                if mod not in STDLIB and not is_local(mod):
                    problems.append((path, node.lineno, mod))

if problems:
    for path, lineno, mod in problems:
        rel = path.relative_to(ROOT).as_posix()
        print(
            f"{rel}:{lineno}: rule broken: external package '{mod}' is not allowed. "
            "Shelf uses only Python's standard library in shelf/ and tests/.",
            file=sys.stderr,
        )
        print(f"  Why: {WHY}", file=sys.stderr)
        print(f"  What to do instead: {FIX}", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
