# Agent Skills Specification Reference

Detailed reference material for creating and editing Claude Code agent skills.
Load this file when you need specifics on frontmatter fields, naming rules,
or the full guardrails table.

---

## Skill Directory Layout

```
~/.claude/skills/<skill-name>/
|-- SKILL.md          # Required - must be uppercase SKILL.md
|-- scripts/          # Optional: executable scripts
|-- references/       # Optional: supplementary documentation
`-- assets/           # Optional: templates, images, data files
```

- **One subdirectory per skill.** Never write a skill as a root-level
  `~/.claude/skills/SKILL.md`.
- **Directory name** must be lowercase, hyphen-separated, and match the `name`
  field in the frontmatter.
- **File name** must be exactly `SKILL.md` (uppercase).

---

## Frontmatter Fields

### Required

| Field         | Constraints |
|---------------|-------------|
| `name`        | Max 64 chars. Lowercase letters, numbers, hyphens only. No leading/trailing/consecutive hyphens. Must match directory name. |
| `description` | Max 1024 chars. Describe what the skill does AND when to use it. Use imperative phrasing ("Use when..."). Include trigger phrases. Focus on user intent, not implementation. |

### Optional

| Field            | Purpose |
|------------------|---------|
| `license`        | License name or bundled license filename |
| `compatibility`  | Max 500 chars. Environment requirements (OS, packages, network) |
| `allowed-tools`  | Space-separated tools pre-approved without confirmation (e.g. `Bash`). Only include tools you fully trust. |
| `metadata`       | Arbitrary key-value map for additional properties |

---

## Description Best Practices

From the [Agent Skills optimization guide](https://agentskills.io/skill-creation/optimizing-descriptions):

- **Use imperative phrasing**: "Use this skill when..." not "This skill does..."
- **Focus on user intent**: Describe what the user is trying to achieve.
- **Be pushy**: Explicitly list trigger contexts, including cases where the user
  doesn't name the domain directly.
- **Keep it concise**: A few sentences to a short paragraph. Hard limit: 1024 chars.
- **Test triggering**: Run eval queries to verify the description activates correctly.

---

## Content Best Practices

From the [Agent Skills best practices guide](https://agentskills.io/skill-creation/best-practices):

- **Add what the agent lacks, omit what it knows.** Don't explain HTTP or what a
  PDF is. Focus on project-specific conventions, domain procedures, non-obvious
  edge cases.
- **Aim for moderate detail.** Concise stepwise guidance with a working example
  outperforms exhaustive documentation.
- **Design coherent units.** A skill should cover one coherent unit of work - not
  too narrow (forcing multiple skills to load), not too broad (hard to activate).
- **Progressive disclosure.** Keep SKILL.md under ~500 lines / 5000 tokens. Move
  detailed reference material to `references/` and tell the agent *when* to load
  each file.
- **Favor procedures over declarations.** Teach the agent *how to approach* a
  class of problems, not *what to produce* for a specific instance.
- **Refine with real execution.** The first draft usually needs refinement. Run
  the skill against real tasks and iterate.

### Effective Patterns

- **Gotchas sections**: Concrete corrections to mistakes the agent will make
  without being told. Keep these in SKILL.md (not references).
- **Output templates**: Provide concrete structure, more reliable than prose.
- **Checklists**: For multi-step workflows with dependencies.
- **Validation loops**: Do work -> run validator -> fix -> repeat.
- **Plan-validate-execute**: For batch/destructive operations - create plan,
  validate against source of truth, then execute.

---

## Script Best Practices

From the [Using scripts guide](https://agentskills.io/skill-creation/using-scripts):

- **No interactive prompts** - agents can't respond to TTY input.
- **Document with `--help`** - this is how the agent learns the interface.
- **Helpful error messages** - say what went wrong, what was expected, what to try.
- **Structured output** - prefer JSON/CSV over free-form text.
- **Separate data from diagnostics** - structured data to stdout, logs to stderr.
- **Idempotent** - agents may retry commands.
- **Pin versions** for one-off commands (e.g. `npx eslint@9.0.0`). <!-- skill-validate: ignore-dependency-scan -->

---

## SKILL.md Template

```markdown
---
name: my-skill-name
description: >
  One or two sentences describing what the skill does AND the trigger phrases
  that should cause Claude Code to invoke it. Use imperative phrasing.
allowed-tools: Bash
---

# Skill Title

## When to use

Brief description of the problem domain and when this skill applies.

## Workflow

1. Step one
2. Step two
3. Step three

## Gotchas

- Non-obvious fact 1
- Non-obvious fact 2

## Validation

Run validation after every change:
\`\`\`bash
uv run scripts/validate-skill.py ~/.claude/skills/my-skill-name
\`\`\`
```

---

## Guardrails - Common Mistakes

| Mistake | Why it breaks | Fix |
|---------|---------------|-----|
| File named `skill.md` (lowercase) | Not discovered by agents | Must be `SKILL.md` (uppercase) |
| Missing opening `---` | CLI can't parse frontmatter; skill silently ignored | Always start with `---` on line 1 |
| Missing `name` field | Malformed frontmatter on reload | `name` is required |
| Missing `description` field | Malformed frontmatter on reload | `description` is required |
| `name` doesn't match directory name | Lookup breaks | Keep them in sync |
| Uppercase or spaces in `name`/directory | Invalid per spec | Lowercase + hyphens only |
| Consecutive hyphens (e.g. `my--skill`) | Invalid per spec | Use single hyphens |
| `name` starts or ends with a hyphen | Invalid per spec | Remove leading/trailing hyphens |
| Skill placed at root (`skills/SKILL.md`) | Blocks subdirectory discovery | Always use a subdirectory |
| `allowed-tools: Bash` on unreviewed scripts | Bypasses confirmation for arbitrary commands | Only pre-approve reviewed tools |
| Renaming `name:` without renaming directory | Skill lookup breaks | Rename both, or revert |
| Full file rewrite that drops frontmatter | Skill silently breaks | Always validate after edits |
| Description over 1024 chars | Exceeds spec limit | Trim to essential trigger info |
| SKILL.md over 500 lines / 5000 tokens | Bloats agent context on activation | Move detail to `references/` |
