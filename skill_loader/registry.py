"""Skill discovery and the three-tier progressive-disclosure loader.

Tier 1 (advertise):  only each skill's frontmatter name + description is
                     injected into the system prompt (~tens of tokens per
                     skill), so the agent knows what exists.
Tier 2 (load):       when a request matches a skill, the full SKILL.md
                     body enters context.
Tier 3 (deep dive):  reference files load on demand; scripts are executed
                     and only their *output* enters context, never the
                     script code itself.

The ContextLedger tallies estimated tokens per tier so the savings vs.
"preload everything" are measurable.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .frontmatter import parse_skill_file
from .validator import validate_skill_dir

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {
    "a", "an", "and", "for", "from", "how", "in", "into", "it", "my",
    "of", "on", "or", "the", "this", "to", "use", "when", "with", "you",
    "your",
}


def estimate_tokens(text: str) -> int:
    """Cheap token estimate (~4 chars per token)."""
    return max(1, len(text) // 4)


@dataclass
class SkillCard:
    """Tier-1 view of a skill: everything the agent sees at startup."""
    name: str
    description: str
    directory: Path

    def advert(self) -> str:
        return f"- {self.name}: {self.description}"


@dataclass
class ContextLedger:
    entries: list[tuple[str, int]] = field(default_factory=list)

    def add(self, label: str, tokens: int) -> None:
        self.entries.append((label, tokens))

    @property
    def total(self) -> int:
        return sum(t for _, t in self.entries)

    def report(self) -> str:
        lines = [f"  {label:<52} {tokens:>7,} tok" for label, tokens in self.entries]
        lines.append(f"  {'TOTAL':<52} {self.total:>7,} tok")
        return "\n".join(lines)


class SkillRegistry:
    def __init__(self, search_paths: list[Path]):
        self.search_paths = [Path(p) for p in search_paths]
        self.cards: dict[str, SkillCard] = {}
        self.rejected: dict[str, list[str]] = {}

    # ---- discovery + tier 1 ---------------------------------------------
    def discover(self) -> None:
        """Scan search paths for */SKILL.md, validate, build tier-1 cards.
        Later search paths do not override earlier ones (project wins)."""
        for root in self.search_paths:
            if not root.is_dir():
                continue
            for skill_dir in sorted(p for p in root.iterdir() if p.is_dir()):
                if not (skill_dir / "SKILL.md").is_file():
                    continue
                errors, _ = validate_skill_dir(skill_dir)
                if errors:
                    self.rejected[skill_dir.name] = errors
                    continue
                meta, _ = parse_skill_file(skill_dir / "SKILL.md")
                name = meta["name"]
                if name not in self.cards:
                    self.cards[name] = SkillCard(name, meta["description"], skill_dir)

    def advertise(self) -> str:
        """Tier 1: the catalog block injected into the system prompt."""
        lines = ["Available skills (load one only when the task needs it):"]
        lines += [card.advert() for card in self.cards.values()]
        return "\n".join(lines)

    # ---- routing -----------------------------------------------------------
    def route(self, request: str) -> list[tuple[str, float]]:
        """Score skills against a request by description-keyword overlap.

        In a real agent this selection happens inside the LLM's forward
        pass — it reads the tier-1 descriptions and picks a match. The
        keyword overlap here is a deterministic stand-in for that
        reasoning, which is also why the description field is the most
        important line of any skill.
        """
        req = set(_WORD_RE.findall(request.lower())) - _STOPWORDS
        scored = []
        for card in self.cards.values():
            desc = set(_WORD_RE.findall(
                (card.name + " " + card.description).lower())) - _STOPWORDS
            overlap = req & desc
            score = len(overlap) / max(1, len(req))
            scored.append((card.name, score))
        return sorted(scored, key=lambda kv: kv[1], reverse=True)

    # ---- tier 2 -----------------------------------------------------------
    def load(self, name: str) -> str:
        """Tier 2: the full SKILL.md body."""
        _, body = parse_skill_file(self.cards[name].directory / "SKILL.md")
        return body

    # ---- tier 3 -----------------------------------------------------------
    def read_reference(self, name: str, relpath: str) -> str:
        path = (self.cards[name].directory / relpath).resolve()
        base = self.cards[name].directory.resolve()
        if base not in path.parents and path != base:
            raise ValueError(f"reference escapes skill dir: {relpath}")
        return path.read_text(encoding="utf-8")

    def run_script(self, name: str, relpath: str, args: list[str] | None = None,
                   stdin_text: str = "") -> str:
        """Execute a bundled script; only its stdout enters context."""
        path = self.cards[name].directory / relpath
        proc = subprocess.run(
            [sys.executable, str(path), *(args or [])],
            input=stdin_text, capture_output=True, text=True, timeout=30,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"{relpath} failed: {proc.stderr.strip()}")
        return proc.stdout

    # ---- accounting ---------------------------------------------------------
    def full_preload_tokens(self) -> int:
        """What the context would cost if every skill (bodies + all
        reference files) were injected upfront instead of on demand."""
        total = 0
        for card in self.cards.values():
            for path in card.directory.rglob("*"):
                if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
                    total += estimate_tokens(path.read_text(encoding="utf-8"))
        return total
