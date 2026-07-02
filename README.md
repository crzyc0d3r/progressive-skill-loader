# progressive-skill-loader

A minimal, dependency-free implementation of the **Agent Skills** pattern:
folders containing a `SKILL.md` (YAML frontmatter + Markdown instructions,
optionally `references/` files and `scripts/`) that an agent loads through
**three-tier progressive disclosure**. See the
[Agent Skills spec](https://code.claude.com/docs/en/skills) for the open
format this mirrors.

## Why progressive disclosure

An agent with dozens of installed workflows can't afford to paste them all
into its system prompt — that would burn a six-figure token budget before
the user types anything. The skills pattern keeps context cost
proportional to what the agent *uses*, not what it *has installed*:

- **Tier 1 — Advertise.** At startup only each skill's frontmatter
  (`name` + `description`) is injected — a couple dozen tokens per skill.
- **Tier 2 — Load.** When the model matches a request to a description,
  the full `SKILL.md` body (workflows, edge cases; recommended ≤ 500
  lines) enters context.
- **Tier 3 — Deep dive.** Reference files load on demand, and bundled
  scripts are *executed* — only their output enters context, never their
  code.

Selection happens purely through the model reading tier-1 descriptions
(no embeddings, no classifier), which makes `description` the single most
important field of a skill. This repo makes all of that concrete and
measurable: a registry, a validator, three sample skills, and a demo that
prints a token ledger comparing progressive loading against preloading
everything.

Skills are not tools: a tool executes a discrete action; a skill injects
procedural knowledge that reshapes how the agent approaches a task.

## Code map

| Path | What it does |
|---|---|
| `skill_loader/frontmatter.py` | Splits the `---` fence, parses the simple YAML scalars/lists in it |
| `skill_loader/validator.py` | Checks a skill folder: required keys, kebab-case name, description length, ≤ 500-line body, referenced files exist |
| `skill_loader/registry.py` | Discovery across search paths, tier-1 catalog, keyword routing (a deterministic stand-in for LLM matching), tier-2 body loading, tier-3 reference reads and sandbox-lite script execution, token ledger |
| `demo.py` | The full seven-step walkthrough with context accounting |
| `validate.py` | CLI: validate one skill or a whole skills directory (exit code for CI) |
| `skills/commit-message/` | Sample skill with a reference file **and** a script (`summarize_diff.py`) |
| `skills/release-notes/` | Sample skill with a reference template |
| `skills/code-review/` | Sample skill, body only |

## Architecture

```mermaid
flowchart LR
    subgraph disk [skills directory]
        S1[commit-message/SKILL.md<br/>references/ scripts/]
        S2[release-notes/SKILL.md]
        S3[code-review/SKILL.md]
    end
    disk -->|discover + validate| R[SkillRegistry]
    R -->|tier 1: name + description only| C[system prompt catalog]
    U[user request] --> M{route by<br/>description match}
    C --> M
    M -->|tier 2| B[full SKILL.md body]
    B -->|tier 3, on demand| REF[reference files]
    B -->|tier 3, execute| SCR[script -> stdout only]
    R --> L[ContextLedger<br/>token accounting]
```

## Run it

```bash
python demo.py                        # seven-step walkthrough + token ledger
python validate.py skills             # validate all bundled skills
python validate.py skills/code-review # validate one skill
```

No third-party packages required (Python 3.10+).

## Write your own skill

```
skills/<kebab-case-name>/
  SKILL.md          # required: --- frontmatter with name + description ---
  references/*.md   # optional: loaded only when the body points to them
  scripts/*.py      # optional: executed; only stdout enters context
```

Run `python validate.py skills/<name>` until it reports `OK`, then
`python demo.py` to watch the loader pick it up.
