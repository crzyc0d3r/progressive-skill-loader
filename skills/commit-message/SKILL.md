---
name: commit-message
description: Write a clear, conventional commit message from staged changes or a diff. Use when the user asks to commit, describe changes, or draft a commit message.
allowed-tools: [bash, read]
---

# Commit message skill

## Workflow

1. Summarize the diff first. Run the bundled helper on the diff text:

   ```
   python scripts/summarize_diff.py < changes.diff
   ```

   Only the summary output enters your context — do not paste raw diffs.
2. Classify the change: `feat`, `fix`, `refactor`, `docs`, `test`, or `chore`.
3. Draft a subject line of at most 50 characters, imperative mood
   ("add", not "added"), no trailing period.
4. Add a body only when the *why* is not obvious from the subject.
   Wrap the body at 72 characters.
5. Check the result against `references/style-guide.md` before answering.

## Edge cases

- Mixed concerns in one diff: propose splitting into multiple commits.
- Generated or vendored files dominating the diff: mention them in one
  line, do not enumerate.
- Empty diff: say so; never invent a message.
