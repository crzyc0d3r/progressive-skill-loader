---
name: code-review
description: Review a pull request or patch for correctness, security, and maintainability. Use when asked to review code, check a PR, or audit a change.
---

# Code review skill

## Checklist, in order

1. **Correctness**: off-by-one, None/null handling, error paths, resource
   cleanup, concurrency hazards.
2. **Security**: injection (SQL/shell/path), missing input validation,
   secrets in code, unsafe deserialization, authz on every new endpoint.
3. **Tests**: does the change include tests that fail without it?
4. **Maintainability**: naming, duplication, dead code, public API churn.

## Output format

- Findings sorted by severity: `blocker`, `major`, `minor`, `nit`.
- Each finding: file, line (if known), one-sentence issue, one-sentence fix.
- End with a verdict: approve, approve-with-nits, or request-changes.

## Rules

- Comment on the diff, not the author.
- If the diff is too large to review responsibly, say so and ask for a split.
