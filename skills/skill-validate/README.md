# Skill Validate

Validates a Claude Code skill against the Agent Skills open standard spec. Checks frontmatter, directory naming, file structure, and flags any deviations from the spec.

## What this does

This skill gives the agent a strict checklist for evaluating whether a skill directory is well-formed according to the [Agent Skills open standard](https://agentskills.io). When the agent runs it against a skill, it reports:

- **Structural issues** - missing `SKILL.md`, invalid directory names, forbidden characters
- **Frontmatter issues** - missing required fields (`name`, `description`), invalid YAML, unknown fields
- **Description quality** - length over the 300-600 char target, exhaustive trigger-phrase inventories (at least 5 quoted phrases), or behavioral rules that belong in the skill body
- **Naming consistency** - whether the `name` field matches the directory name
- **Content basics** - whether the body is non-empty
- **Undeclared dependencies** - external command-line tools the skill shells out to (`uv`, `gh`, `gcloud`, `kubectl`, `mvn`, `docker`, ...) that no Prerequisites section, `compatibility` field, or `README.md` tells the reader about

The output is a structured pass/fail/warn report with every violation called out specifically, so fixes are straightforward.

This skill validates structure and reports problems. It does not rewrite files.

## When to use

- **After writing a new skill** - confirm it meets the spec before committing
- **After editing an existing skill** - catch accidental frontmatter breakage
- **Before sharing a skill publicly** - avoid shipping structural bugs

Invoke it by saying things like "validate this skill", "check this skill against the spec", or `/skill-validate <name>`.

## How it resolves skills

If you pass a bare name (no slashes), it searches in this order:

1. `${AGENTIC_SKILLS_REPO_PATH}/skills/<name>` (if the env var is set)
2. `~/.claude/skills/<name>`
3. `.claude/skills/<name>` (project-level)

You can also pass a full path directly.

## What a report looks like

```
Skill: my-skill
Path: /Users/you/.claude/skills/my-skill/SKILL.md

CHECKS
------
[PASS] SKILL.md exists
[FAIL] name matches directory: frontmatter says 'MySkill' but directory is 'my-skill'
[WARN] Unknown frontmatter field: 'author'

SUMMARY
-------
8 passed, 1 failed, 1 warning

FAIL: Skill has 1 spec violation(s). Fix before use.
```

## Debugging a dependency warning

To see every external tool the scan found, where each is invoked, and whether it
counts as declared:

```bash
uv run scripts/validate-skill.py --list-tools <skill-directory>
```

A tool counts as declared when it appears in the `compatibility` frontmatter
field, or under a Prerequisites / Requirements / Dependencies heading in
`SKILL.md` or `README.md`. A passing mention in prose does not count.

If a line quotes a command the skill does not actually run - sample log output, or
a doc about another tool - exempt that line with the marker
`skill-validate: ignore-dependency-scan` (in markdown, inside an HTML comment).

## Prerequisites

- [uv](https://docs.astral.sh/uv/) - runs the validator and installs [PyYAML](https://pyyaml.org), which parses the skill frontmatter
- Python 3.11+

## See also

- [`skill-activation-check`](../skill-activation-check) measures whether a skill triggers for sample requests
- The full spec reference lives in `references/SPEC-REFERENCE.md` in this skill's directory
