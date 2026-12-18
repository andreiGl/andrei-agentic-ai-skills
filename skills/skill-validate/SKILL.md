---
name: skill-validate
description: >
  Validates a Claude Code skill against the Agent Skills open standard. Checks frontmatter fields, naming rules,
  file structure, required content, and external tool declarations. Use after creating or editing a skill, before
  publishing it, or when the user asks to validate or check a skill against the spec.
allowed-tools: Bash, Read
compatibility: Requires uv and Python 3.11+. uv installs PyYAML.
---

# Skill Validate

Validate a Claude Code skill against the Agent Skills open standard. Report every violation.
Review quality separately from structural validation.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) - runs the validator and installs [PyYAML](https://pyyaml.org) on first use
- Python 3.11+

## Usage

Invoke with the skill name or path:
```
/skill-validate <name>
/skill-validate path/to/skill-dir
```

If `$ARGUMENTS` is a bare name (no slashes), resolve the skill directory in this order:
1. `${AGENTIC_SKILLS_REPO_PATH}/skills/<name>` (if `AGENTIC_SKILLS_REPO_PATH` is set)
2. `~/.claude/skills/<name>`
3. `.claude/skills/<name>` (project-level)

---

## Step 1 - Locate the skill

```bash
# If AGENTIC_SKILLS_REPO_PATH is set, check there first
ls "${AGENTIC_SKILLS_REPO_PATH}/skills/$ARGUMENTS/SKILL.md" 2>/dev/null \
  || ls ~/.claude/skills/$ARGUMENTS/SKILL.md 2>/dev/null \
  || ls .claude/skills/$ARGUMENTS/SKILL.md 2>/dev/null
```

If `SKILL.md` is not found, report: `ERROR: No SKILL.md found for '<name>'. Checked: [list of paths checked]` and stop.

---

## Step 2 - Read the skill

Read the full `SKILL.md` file. Do not summarize or skip any section.

---

## Step 3 - Run the validator script

Run the bundled script first - it catches all structural checks automatically:

```bash
uv run "${CLAUDE_SKILL_DIR}/scripts/validate-skill.py" <skill-directory>
# or with JSON output:
uv run "${CLAUDE_SKILL_DIR}/scripts/validate-skill.py" --json <skill-directory>
```

Record the script output. Then proceed to Step 4 to confirm any warnings and
add the human-readable report format.

If the script reports an undeclared external tool dependency, re-run with
`--list-tools` to see every tool it detected, where each is invoked, and whether
it counts as declared:

```bash
uv run "${CLAUDE_SKILL_DIR}/scripts/validate-skill.py" --list-tools <skill-directory>
```

To sweep a whole collection for undeclared tools rather than one skill:

```bash
for d in <skills-root>/*/; do
  uv run "${CLAUDE_SKILL_DIR}/scripts/validate-skill.py" --json --list-tools "$d" \
    | python3 -c 'import json,sys; d=json.load(sys.stdin); u=[t["tool"] for t in d["tools"] if not t["declared"]]; print(d["skill_dir"], *u) if u else None'
done
```

## Step 4 - Confirm all checks

Work through every check below. Record each result as PASS, FAIL, or WARN.

### File structure checks

| Check | Rule |
|---|---|
| `SKILL.md` exists | Required file present in skill directory |
| Directory name valid | Lowercase, hyphens only, 1-64 chars, no leading/trailing/consecutive hyphens |
| No forbidden characters | Directory name contains only `a-z`, `0-9`, `-` |

### Frontmatter checks

| Check | Rule |
|---|---|
| Frontmatter present | File starts with `---` delimited YAML block |
| Frontmatter is valid YAML | Content between `---` delimiters must parse as a YAML mapping without errors (e.g. unquoted colons in values) |
| `name` present | Required field with a string value |
| `name` value matches directory | `name` in frontmatter must exactly equal the directory name |
| `name` format valid | Lowercase, hyphens only, 1-64 chars, no leading/trailing/consecutive hyphens |
| `description` present | Required field with a string value |
| `description` non-empty | Must not be blank or whitespace only |
| `description` length | Must be at most 1,024 characters |
| `description` quality | WARN if >600 chars, at least 5 quoted phrases, or behavioral rules ("Do NOT invoke", "Invoke manually with /") present - these are signs of bloat the validator script flags |
| `allowed-tools` format | If present: non-empty, space-separated string |
| `license` format | If present: string value |
| `compatibility` format | If present: string value of at most 500 characters |
| `metadata` format | If present: YAML mapping |
| No unknown frontmatter fields | Warn on any field not in the spec: `name`, `description`, `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `model`, `effort`, `context`, `agent`, `hooks`, `paths`, `shell`, `license`, `compatibility`, `metadata` |

### Body checks

| Check | Rule |
|---|---|
| Body present | Content exists after frontmatter |
| Body non-empty | At least one non-whitespace line after frontmatter |
| Bold list labels in AskUserQuestion text | WARN for `- **Label**: value` within 11 lines after `AskUserQuestion` - other markdown forms are not covered |

### Dependency declaration checks

| Check | Rule |
|---|---|
| External tools declared | WARN for each non-stock tool the skill invokes that is named nowhere a reader would look - see below for what the script scans and what counts as a declaration |

The script owns this check. Do not re-derive it by reading the skill yourself;
report what the script found, and use `--list-tools` to see where each hit is.

**What it scans:** `SKILL.md`, `README.md`, and every file under `scripts/`,
`references/`, `assets/`, and `templates/`, at any depth. In markdown, only
fenced/indented code blocks and inline code spans count - prose can mention a
tool without running it. It recognises shell command position (including `sudo`,
env-var prefixes and loop bodies), `uv`/`deno` shebangs, and list-form
`subprocess.run(["gcloud", ...])` calls. <!-- skill-validate: ignore-dependency-scan -->

**What counts as a declaration:** the `compatibility` frontmatter field, or a
section of `SKILL.md`/`README.md` under a heading naming what the skill needs
(Prerequisites, Requirements, Dependencies, External tools, You will need,
Before you start). A mention in passing prose does not count, and neither does
the command itself appearing inside such a section.

**The check is a floor, not a proof.** It matches a fixed list of known tools, so
a vendor CLI outside that list or a command assembled at runtime passes silently.
Never report "no undeclared dependencies" as a guarantee that none exist.

When reporting a warning, also check whether the dependency is load-bearing at
all: a Python script with `dependencies = []` in its PEP 723 header runs
identically under `python3`, so `uv run` buys nothing and the requirement can be <!-- skill-validate: ignore-dependency-scan -->
dropped rather than documented. Listing the tool is all a declaration needs - do
not ask for install instructions.

A line that quotes a command the skill does not run - sample log output, or a doc
whose subject *is* other tools' commands - can opt out with the marker
`skill-validate: ignore-dependency-scan` on that line (in markdown, an HTML
comment keeps it invisible). It is deliberately line-scoped, so recommend it per
line rather than as a blanket exemption; a skill that tells the agent to run
something is using it, however briefly.

### Naming consistency checks

| Check | Rule |
|---|---|
| `name` matches parent dir | `name` field value == basename of skill directory |

---

## Step 5 - Report results

Present a structured report:

```
Skill: <name>
Path: <full path to SKILL.md>

CHECKS
------
[PASS/FAIL/WARN] <check name>: <detail if FAIL or WARN>
...

SUMMARY
-------
<N> passed, <N> failed, <N> warnings

<If all passed>: PASS: Skill passes spec validation.
<If any failed>: FAIL: Skill has <N> spec violation(s). Fix before use.
<If warnings only>: WARN: Skill passes with <N> warning(s).
```

List every FAIL and WARN with:
- The specific rule that was violated
- The exact value that caused the failure
- What the correct value should be

---

## Gotchas

- `name` in frontmatter must **exactly** match the directory name - including case. Even a single character difference is a FAIL.
- A skill directory named `my--skill` (consecutive hyphens) is invalid even if `SKILL.md` is otherwise well-formed.
- Frontmatter must be the very first thing in the file - any content before the opening `---` is a FAIL.
- Unknown frontmatter fields are a WARN not a FAIL - they may be Claude Code extensions beyond the base spec.
- Structural spec violations are FAIL; description quality issues (length, phrase inventory, body-rule leakage) are WARN. The validator flags description quality as a service to the author - it does not enforce a style mandate.
- `AskUserQuestion` does not render markdown. The validator checks for `- **Label**: value` within 11 lines after a call. It does not detect backtick spans, italics, or other markdown shapes.
- A declaration only counts where a reader will actually see it: under a Prerequisites-style heading, or in `compatibility`. A tool mentioned in passing prose, or in a code comment inside a script, does not clear the check.
- "Setup" and "Installation" are deliberately *not* declaration headings. A workflow step named `## Step 1 - Setup` would let a command declare itself just by being the thing that step runs.
- Tools every developer machine already has (`git`, `curl`, `grep`, `python3`, `bash`) are deliberately not checked. Declaring those is noise, and a warning nobody acts on trains the reader to skip the whole section.
- A `uv run` shebang on a bundled script is a real dependency even when `SKILL.md` never mentions `uv` - which is why the scan reads the script files, not just the body. <!-- skill-validate: ignore-dependency-scan -->

For the full spec reference (frontmatter fields, guardrails table, templates,
and best practice details), read `references/SPEC-REFERENCE.md`.
