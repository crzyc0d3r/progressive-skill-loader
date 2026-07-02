---
name: release-notes
description: Draft user-facing release notes from a list of merged changes. Use for changelog entries, version announcements, or release summaries.
---

# Release notes skill

## Workflow

1. Group changes into: Highlights, Improvements, Fixes, Breaking changes.
2. Rewrite each item for users, not engineers — lead with the benefit,
   drop internal ticket numbers and module names.
3. Breaking changes always come with a migration step, even a one-liner.
4. Follow the structure in `references/template.md` exactly.

## Rules

- No marketing superlatives ("blazing", "revolutionary").
- One line per change; link PRs in parentheses when URLs are provided.
- If there are no user-visible changes, say so honestly.
