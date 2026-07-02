"""Minimal YAML-frontmatter parsing for SKILL.md files.

Skill frontmatter in practice is a handful of scalar keys (name,
description, license, allowed-tools ...), so a small stdlib parser that
handles scalars and inline lists is enough — no external YAML dependency.
"""

from __future__ import annotations

from pathlib import Path


def split_frontmatter(text: str) -> tuple[str | None, str]:
    """Return (frontmatter_block, body). frontmatter_block is None when
    the file does not start with a '---' fence."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:])
    return None, text  # unterminated fence


def parse_simple_yaml(block: str) -> dict:
    """Parse `key: value` scalars and inline `[a, b]` lists."""
    data: dict = {}
    for raw in block.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            data[key.strip()] = [
                v.strip().strip("\"'") for v in value[1:-1].split(",") if v.strip()
            ]
        else:
            data[key.strip()] = value.strip("\"'")
    return data


def parse_skill_file(path: Path) -> tuple[dict, str]:
    """Read a SKILL.md and return (metadata, markdown_body).

    Raises ValueError when the frontmatter fence is missing, since the
    frontmatter is what tier-1 advertising is built from.
    """
    text = path.read_text(encoding="utf-8")
    block, body = split_frontmatter(text)
    if block is None:
        raise ValueError(f"{path}: missing '---' YAML frontmatter fence")
    return parse_simple_yaml(block), body
