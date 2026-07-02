"""CLI validator for skill folders.

Usage:
    python validate.py skills/commit-message      # one skill
    python validate.py skills                     # a directory of skills

Exit code 0 when every checked skill is valid, 1 otherwise.
"""

from __future__ import annotations

import sys
from pathlib import Path

from skill_loader.validator import validate_skill_dir


def check(skill_dir: Path) -> bool:
    errors, warnings = validate_skill_dir(skill_dir)
    status = "OK" if not errors else "INVALID"
    print(f"{skill_dir}  ->  {status}")
    for e in errors:
        print(f"  error   {e}")
    for w in warnings:
        print(f"  warning {w}")
    return not errors


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        raise SystemExit(2)

    target = Path(sys.argv[1])
    if (target / "SKILL.md").is_file():
        dirs = [target]
    else:
        dirs = sorted(p for p in target.iterdir()
                      if p.is_dir() and (p / "SKILL.md").is_file())
    if not dirs:
        print(f"no SKILL.md found under {target}")
        raise SystemExit(1)

    ok = all([check(d) for d in dirs])
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
