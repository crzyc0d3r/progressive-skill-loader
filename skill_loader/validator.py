"""Validate a skill folder against the SKILL.md conventions.

Checks (errors block loading, warnings do not):
  E1  SKILL.md exists
  E2  frontmatter fence present and parseable
  E3  required keys: name, description
  E4  name is kebab-case (lowercase letters/digits, hyphen-separated), <= 64 chars
  E5  description is non-empty and <= 1024 chars
  W1  name should match the folder name
  W2  body should stay under 500 lines (spec recommendation)
  W3  references/... and scripts/... paths mentioned in the body should exist
"""

from __future__ import annotations

import re
from pathlib import Path

from .frontmatter import parse_skill_file

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PATH_RE = re.compile(r"\b((?:references|scripts)/[\w.\-/]+)")


def validate_skill_dir(skill_dir: Path) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for one skill folder."""
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"E1: {skill_dir} has no SKILL.md"], warnings

    try:
        meta, body = parse_skill_file(skill_md)
    except ValueError as exc:
        return [f"E2: {exc}"], warnings

    name = str(meta.get("name", "")).strip()
    description = str(meta.get("description", "")).strip()

    if not name:
        errors.append("E3: frontmatter is missing required key 'name'")
    if not description:
        errors.append("E3: frontmatter is missing required key 'description'")

    if name:
        if not KEBAB_RE.match(name):
            errors.append(f"E4: name '{name}' is not kebab-case")
        if len(name) > 64:
            errors.append(f"E4: name is {len(name)} chars (max 64)")
        if name != skill_dir.name:
            warnings.append(
                f"W1: name '{name}' does not match folder '{skill_dir.name}'"
            )

    if description and len(description) > 1024:
        errors.append(f"E5: description is {len(description)} chars (max 1024)")

    n_lines = len(body.splitlines())
    if n_lines > 500:
        warnings.append(f"W2: body is {n_lines} lines (recommended <= 500)")

    for rel in sorted(set(PATH_RE.findall(body))):
        if not (skill_dir / rel).exists():
            warnings.append(f"W3: body references missing file '{rel}'")

    return errors, warnings
