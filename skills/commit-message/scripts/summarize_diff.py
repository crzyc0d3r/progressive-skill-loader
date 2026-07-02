"""Summarize a unified diff read from stdin.

Prints per-file added/removed line counts and a one-line total, so an
agent can reason about a large diff without loading it into context.
"""

import sys
from collections import defaultdict


def main() -> None:
    stats: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    current = "(unknown)"
    for line in sys.stdin:
        if line.startswith("+++ "):
            current = line[4:].strip().lstrip("b/")
        elif line.startswith("+") and not line.startswith("+++"):
            stats[current][0] += 1
        elif line.startswith("-") and not line.startswith("---"):
            stats[current][1] += 1

    if not stats:
        print("empty diff")
        return

    total_add = total_del = 0
    for path, (added, removed) in sorted(stats.items()):
        print(f"{path}: +{added} -{removed}")
        total_add += added
        total_del += removed
    print(f"total: {len(stats)} file(s), +{total_add} -{total_del}")


if __name__ == "__main__":
    main()
