"""End-to-end walkthrough of how an agent uses skills, in seven steps:

  1. discover skill folders          5. load the winning SKILL.md (tier 2)
  2. validate each skill             6. deep-dive references (tier 3)
  3. advertise frontmatter (tier 1)  7. execute a bundled script (tier 3)
  4. route a user request

Along the way a ContextLedger tallies estimated tokens, and the final
report compares progressive loading against preloading every skill.

Usage:  python demo.py
"""

from __future__ import annotations

from pathlib import Path

from skill_loader import ContextLedger, SkillRegistry, estimate_tokens
from skill_loader.validator import validate_skill_dir

HERE = Path(__file__).parent

FAKE_DIFF = """\
--- a/app/auth.py
+++ b/app/auth.py
@@ -10,6 +10,9 @@
+def rotate_token(user):
+    token = issue_token(user)
+    return token
--- a/tests/test_auth.py
+++ b/tests/test_auth.py
@@ -1,3 +1,8 @@
+def test_rotate_token():
+    assert rotate_token(user).valid
-    old_assertion()
"""


def banner(step: int, title: str) -> None:
    print(f"\n=== step {step}: {title} " + "=" * max(1, 58 - len(title)))


def main() -> None:
    ledger = ContextLedger()

    # 1. discover -----------------------------------------------------------
    banner(1, "discover")
    registry = SkillRegistry([HERE / "skills"])
    registry.discover()
    print(f"found {len(registry.cards)} valid skill(s): "
          + ", ".join(registry.cards))
    for name, errs in registry.rejected.items():
        print(f"rejected {name}: {errs}")

    # 2. validate (show the report the registry acted on) ---------------------
    banner(2, "validate")
    for card in registry.cards.values():
        errors, warnings = validate_skill_dir(card.directory)
        status = "OK" if not errors else "INVALID"
        print(f"{card.name:<16} {status}"
              + (f"  warnings: {warnings}" if warnings else ""))

    # 3. tier 1: advertise -----------------------------------------------------
    banner(3, "advertise (tier 1)")
    catalog = registry.advertise()
    print(catalog)
    ledger.add("tier 1: skill catalog in system prompt", estimate_tokens(catalog))

    # 4. route a request ---------------------------------------------------------
    banner(4, "route request")
    request = "please draft a commit message for my staged changes"
    print(f"user request: {request!r}")
    scores = registry.route(request)
    for name, score in scores:
        print(f"  {name:<16} score {score:.2f}")
    chosen = scores[0][0]
    print(f"-> matched skill: {chosen} "
          "(an LLM would make this match by reading the descriptions)")

    # 5. tier 2: load ------------------------------------------------------------
    banner(5, "load SKILL.md body (tier 2)")
    body = registry.load(chosen)
    print(body.splitlines()[0] if body.splitlines() else "(empty)")
    print(f"... {len(body.splitlines())} lines total, loaded only now")
    ledger.add(f"tier 2: {chosen} body", estimate_tokens(body))

    # 6. tier 3: reference deep dive ------------------------------------------
    banner(6, "deep dive reference (tier 3)")
    ref = registry.read_reference(chosen, "references/style-guide.md")
    print(ref.strip().splitlines()[0])
    print(f"... {len(ref.splitlines())} lines, loaded on demand")
    ledger.add("tier 3: references/style-guide.md", estimate_tokens(ref))

    # 7. tier 3: script execution ------------------------------------------------
    banner(7, "execute bundled script (tier 3)")
    out = registry.run_script(chosen, "scripts/summarize_diff.py",
                              stdin_text=FAKE_DIFF)
    print(out.strip())
    print("(only this output entered context — never the script's code)")
    ledger.add("tier 3: summarize_diff.py output", estimate_tokens(out))

    # accounting ----------------------------------------------------------------
    banner(0, "context accounting")
    print("progressive loading actually consumed:")
    print(ledger.report())
    preload = registry.full_preload_tokens()
    print(f"\npreloading every skill upfront would cost ~{preload:,} tok "
          f"before the user says a word.")
    saved = max(0, preload - ledger.total)
    print(f"progressive disclosure saved ~{saved:,} tok on this task, and "
          "the gap widens with every installed skill.")


if __name__ == "__main__":
    main()
