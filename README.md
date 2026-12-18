# Andrei's Agentic AI Skills

> [!NOTE]
> Shared as-is. These work for me but haven't been tested much beyond my own setup,
> so your mileage may vary.

Claude Code skills - a persistent cross-project knowledge base, guidelines for how work
gets carried out, and guidelines for how the result reads - plus session save/restore,
a custom status line, and an UpNote MCP server shared by Claude and Codex.

The UpNote server has been validated locally in both clients, including their desktop
apps. The skills, knowledge-base hooks, status line and mods retain their Claude-specific
installation below; this does not claim that the whole repository is portable to Codex.

## Contents

- [Installation](#installation)
  - [Copy](#copy)
  - [Symlink (what I run)](#symlink-what-i-run)
  - [What deliberately stays out of the symlinks](#what-deliberately-stays-out-of-the-symlinks)
- [Skills](#skills)
  - [Working and writing](#working-and-writing)
  - [Skill evaluation](#skill-evaluation)
  - [Knowledge base](#knowledge-base)
  - [Session persistence](#session-persistence)
  - [Mailbox](#mailbox)
  - [Where triggers live](#where-triggers-live)
- [How the knowledge base works](#how-the-knowledge-base-works)
- [Status line](#status-line)
- [Skill invocation log](#skill-invocation-log)
- [Experience entry check](#experience-entry-check)
- [KB maintenance check](#kb-maintenance-check)
- [Knowledge base auto-commit](#knowledge-base-auto-commit)
- [UpNote MCP server](#upnote-mcp-server)
- [License](#license)
- [KB actions band (plugin)](#kb-actions-band-plugin)
- [Mods](#mods)
- [Session hooks](#session-hooks)

## Installation

Clone it wherever you keep repositories - `~/myProjects` below is a placeholder,
substitute your own:

```bash
git clone https://github.com/andreiGl/andrei-agentic-ai-skills.git ~/myProjects/andrei-agentic-ai-skills
```

Then either copy the pieces into `~/.claude/`, or symlink them so this repo stays the
source of truth. Claude Code follows symlinks, and skills registered through one behave
identically.

### Copy

```bash
REPO=~/myProjects/andrei-agentic-ai-skills
cp -R "$REPO"/skills/* ~/.claude/skills/
cp -R "$REPO"/knowledge ~/.claude/knowledge
```

Simple, but edits made while working don't flow back - you have to remember to copy
them across, and in practice you won't.

### Symlink (what I run)

```bash
REPO=~/myProjects/andrei-agentic-ai-skills
for s in "$REPO"/skills/*/; do ln -sfn "$s" ~/.claude/skills/"$(basename "$s")"; done
ln -sfn "$REPO"/statusline-command.sh ~/.claude/statusline-command.sh
ln -sfn "$REPO"/skill-invocation-log.sh ~/.claude/skill-invocation-log.sh
ln -sfn "$REPO"/kb-session-end.sh ~/.claude/kb-session-end.sh
ln -sfn "$REPO"/kb-session-start.sh ~/.claude/kb-session-start.sh
ln -sfn "$REPO"/kb-maintenance-check.py ~/.claude/kb-maintenance-check.py
ln -sfn "$REPO"/kb-autocommit.sh ~/.claude/kb-autocommit.sh
ln -sfn "$REPO"/knowledge/CLAUDE.md ~/.claude/knowledge/CLAUDE.md
ln -sfn "$REPO"/knowledge/raw/README.md ~/.claude/knowledge/raw/README.md
ln -sfn "$REPO"/knowledge/presentation ~/.claude/knowledge/presentation
```

Editing a skill now edits the repo, and `git status` shows the change.

Three skills are the exception on my machine: `argue-from-sources`,
`behavioral-guidelines` and `writing-guidelines`. Their links in `~/.claude/skills/`
point to a fixed copy in
`~/.local/share/andrei-agentic-ai-skills/releases/<sha256>/skills/`, not to the repo.
Codex reads the same copy through `~/.agents/skills/`, so both agents run the same
version. A repo edit in progress does not change it. `manifest.json` in that directory
lists each file with its hash. To update the copies, make a new release directory and
move both sets of links to it. Repo edits to these three skills do nothing until then.

Install UpNote separately using [its instructions](https://github.com/andreiGl/upnote-mcp#install).
For a server shared by Claude and Codex, keep the active code in a versioned copy
outside the working checkout. Repository edits and pulls then cannot change a running
server unexpectedly. Test both clients before switching that copy, and reconnect their
MCP sessions after a switch.

Claude Code discovers skills at `~/.claude/skills/<name>/SKILL.md`, one level deep.
Nesting them in subdirectories stops them being registered.

### What deliberately stays out of the symlinks

`INDEX.md`, `learnings.md`, `gotchas.md`, `active-context.md`, and the contents of
`pages/`, `experiences/`, and `raw/` stay as real files in `~/.claude/knowledge/`.

Those accumulate real notes about real work. Symlinking them would put every recorded
learning straight into this repo's working tree, one `git add -A` away from being
published. The copies here are empty templates for a fresh install - they're meant to
diverge from a live knowledge base, which is why they aren't linked.

The same reasoning applies to [`CLAUDE.md`](CLAUDE.md) at the repo root: it's an example
of the wiring, not a symlink target, because global instructions tend to accumulate
project-specific and private rules over time.

The knowledge skills do nothing until the global `CLAUDE.md` names them, so Claude knows
they exist and reaches for the Skill tool. When each one fires is stated inside the skill,
not there. See [`CLAUDE.md`](CLAUDE.md) in this repo for the wiring I use - copy the
`## Knowledge base` section into your own `~/.claude/CLAUDE.md`.

Editing these? Read [MAINTENANCE.md](MAINTENANCE.md) first. The skills read what each
other write, and the defects that matter live in those seams - they degrade silently
rather than erroring.

## Skills

### Working and writing

| Skill | Description |
| :--- | :--- |
| [`behavioral-guidelines`](skills/behavioral-guidelines) | How to carry out a task: surface assumptions, keep it simple, make surgical changes, define checkable success criteria, ground every claim in a source actually opened |
| [`writing-guidelines`](skills/writing-guidelines) | How the result reads: plain language, no invented terms, register matched to the venue, none of the sentence shapes that mark text as machine-written |
| [`argue-from-sources`](skills/argue-from-sources) | Holding a position against an opponent who checks your work: use their own numbers against their conclusion, record concessions when they are made, never escalate tone or overstate a claim |

These were one file until its description, which named code in every clause, stopped
matching a long piece of research and argument that had no code in it. Split so each half
carries a description for its own kind of work; they compose, and each points at the other.

The writing half applies to any prose, in any language, whether or not code is involved -
comments and commit messages, and equally reports, emails, and forum posts.

### Skill evaluation

- [`skill-activation-check`](skills/skill-activation-check) measures whether a skill triggers. It runs a labelled set of positive, distractor, and sibling requests in sandboxed headless sessions. Scores cover recall, precision, and F1, with a 0.7/0.7 gate. `--repeat N` reports strict all-runs verdicts and per-row fire rates. Rows can stage files in the sandbox. Setup and login failures stop the suite instead of scoring as misses. This limit applies to gateway-token logins only. `optimize-description.py` proposes and tests description rewrites.
- [`skill-validate`](skills/skill-validate) checks a skill against the Agent Skills open standard. It validates frontmatter, names, file structure, required content, and external tool declarations. It complements `skill-activation-check`, which measures trigger behavior.

The sandbox stages only the skill under test (plus any sibling a routing row names) into a
temp `HOME` with no hooks, no MCP servers, and no other skills, and locks the session's
tools to Skill plus read-only - a test row cannot touch anything real. When a skill
"stops firing", its diagnose mode checks the two silent causes first: the 1,536-character
description cap, and the listing budget that drops least-invoked skills first. When
wording is confirmed as the culprit, `optimize-description.py` closes the loop: it
proposes description rewrites from measured failures and tests each candidate against a
held-out split, selecting by test score. Design adapted from UiPath/coder-eval's
check-skill and anthropics/skills skill-creator (both Apache-2.0).

### Knowledge base

Five skills that maintain a knowledge base carrying context across sessions.

| Skill | What it does |
| :--- | :--- |
| [`load-knowledge`](skills/load-knowledge) | Reads the KB into context before work starts |
| [`update-knowledge`](skills/update-knowledge) | Writes back whatever the session produced |
| [`build-knowledge`](skills/build-knowledge) | Creates a KB, or adds a project to one |
| [`check-knowledge`](skills/check-knowledge) | Verifies the KB against its own conventions, and pages against the code they describe |
| [`synthesize-knowledge`](skills/synthesize-knowledge) | Distills repeated experience into patterns |

Each skill's `## When to run` section states when it fires. This table stays out of that
on purpose - see below.

### Session persistence

Two skills for moving a set of live sessions across an IDE or machine restart.

| Skill | What it does |
| :--- | :--- |
| [`save-sessions`](skills/save-sessions) | Snapshots recently-active session IDs (custom title -> summary -> last prompt) to `~/.claude/saved-sessions.json`, merging into earlier saves |
| [`resume-sessions`](skills/resume-sessions) | Bulk-resumes saved sessions, one tmux window each, from a single terminal tab; detects still-live sessions via `ps` and skips them |

Both have a script next to the SKILL.md, and the SKILL.md says to run the script first -
the manual procedure is the fallback. They need `tmux` on the resume side (it degrades to
printed commands without it) and read session transcripts under `~/.claude/projects/`.

### Mailbox

| Skill | What it does |
| :--- | :--- |
| [`mailbox-session-pair`](skills/mailbox-session-pair) | **Retired 2026-11-07:** the mailbox channel to the work install is stopped, and notes now go through UpNote. Kept for reference: connects a new pair of named sessions, one per lane, to a thread in the [claude-mailbox](https://github.com/andreiGl/claude-mailbox) |

The `mailbox-band` mod does the same steps from a button when it is installed.

### Where triggers live

Every skill owns its trigger, and nothing outside it restates the condition. `CLAUDE.md`
names the skills and how to invoke them. It carries conditions only for stated exceptions:
when the two guideline skills and `load-knowledge` run, and the rebuttal route. For those,
it says the skills' descriptions do not narrow its rules.

Where inside the skill depends on the shape of the condition. The five knowledge skills
each have a list of them - counts, dates, whether you asked - so each carries a
`## When to run` section near the top of its `SKILL.md`. The two guideline skills answer
"always", which fits in the description and needs no section. A heading that says
"always" carries nothing and becomes a third copy to keep in sync.

This started as a bug worth recording. `CLAUDE.md` claimed each skill stated its own
trigger and then restated all five, and the copies had already drifted: it told
`update-knowledge` to run after any substantial task, while that skill's description
said to run only when the task produced something memorable. The skill's own body said
the first - the experience entry is unconditional, and `synthesize-knowledge` needs quiet
sessions to produce one - so the description was the copy that was wrong, and the obvious
fix of deferring to it would have starved the synthesis input.

`MAINTENANCE.md` Rule 3 sweeps for restated thresholds, this file included. It was added
to that sweep after this table was found holding two of them.

## How the knowledge base works

Context windows reset between sessions. Some facts aren't recoverable from the code at
all - how an external system actually behaves, why one approach was chosen over
another, which failure mode already burned you twice. The knowledge base is where
those go.

```
knowledge/
├── CLAUDE.md           - conventions and structure (the single source for them)
├── INDEX.md            - every page, with project, tags, and covered paths
├── learnings.md        - chronological journal across projects
├── gotchas.md          - one-line sharp facts
├── active-context.md   - open work and areas in flux
├── pages/<project>/    - curated pages, one directory per repo
├── experiences/        - per-session notes
└── raw/                - source material before extraction
```

The gate that keeps it useful:

> "Can this fact be derived from reading the code in under 3 tool calls?"

If yes, it doesn't become a page. A knowledge base that restates the codebase goes
stale silently and stops being read - the discipline is discarding most of what you
gather.

A second question follows: "Would one web search, or a model's own knowledge, give this
fact?" If yes, it isn't recorded either. In an A/B test on two models, the knowledge
base paid off on private-system facts and added nothing on public ones. The full gate
is in [`knowledge/CLAUDE.md`](knowledge/CLAUDE.md).

Two header fields drive everything. `Tags` decides what `load-knowledge` pulls in for
a given task; `Covers` (repo-relative path globs) lets `check-knowledge` map recent
commits onto the pages that claim to describe them. A page with neither will never
surface and never be verified.

There's a [presentation deck](knowledge/presentation/knowledge-base-deck.html)
walking through the system - clone and open it in a browser.

## Skill invocation log

[`skill-invocation-log.sh`](skill-invocation-log.sh) is a `Stop` hook that records, once
per turn, whether the guidance skills were invoked in that session:

```
2026-08-21T18:50:46Z 64654c2f wg=yes bg=yes skills=5 writes=0 sh=131 self=yes
```

Session, whether the writing and work guidance skills were invoked, how many skill
invocations in total, how many `Write`/`Edit` calls, how many shell commands that look
like they changed a file, and whether the session edited this repository.

`sh` exists because `writes` alone is blind. A session driven through heredocs, `sed`, and
inline scripts logs `writes=0` while rewriting twenty five files, and the first version of
this hook recorded exactly that. The line above is real: zero `Write` calls, 131 shell
commands that touched files.

`self=yes` marks a session that **edited** this repository, not one that mentioned it. The
first version grepped the whole transcript for the repo name, which also caught sessions
that merely discussed it. Over-exclusion is the expensive direction: sample size is the
scarce resource, and the first four lines ever collected were worthless precisely because
all of them were `self=yes`. Those sessions invoke the guidance skills by construction, so
counting them as successes flatters the rate.

### How the rate is computed

Agreed with a second install of this hook so both sides measure the same thing. Written
down here because an agreement that lives only in a chat is not an agreement.

1. Group records by session id and keep the final one. The hook fires per turn while every
   column is session-cumulative, so counting lines weights by session length rather than by
   session.
2. Drop sessions where the relevant field reads `n/a`, and sessions where `writes + sh` is
   zero. `n/a` means the skill was never installed, so the session could not have invoked
   it; scoring that as `no` pads the rate with impossible cases.
3. Keep `self=yes` sessions in the source set. `self` is a hint, not an exclusion rule.
4. Classify each remaining session by hand as `meta` or `ordinary`, from what it was doing.
5. Report each non-invocation rate twice: over all eligible sessions, and over ordinary
   sessions only.
6. Report the distinct session count beside each rate.
7. Under ten sessions in a view, call that view insufficient data rather than a rate.

Steps 3 and 4 replace an earlier rule that excluded `self=yes` outright. That rule was
argued from inflation: sessions editing this repository invoke the guidance skills by
construction, so counting them as successes flatters the number. The argument only runs one
way. It drops meta-work that scored `yes` and silently keeps meta-work that scored `no`,
which makes the rate depend on which way the meta-work happened to fall. The parallel
install produced exactly that case: a session authoring and validating skills, including
running a validator against `behavioral-guidelines`, which never invoked it and recorded
`self=no` because it touched no path naming this repository.

Manual classification is affordable because the eligible set is small. If it stops being
small, that is a better problem than an exclusion rule with a bias in it.

First comparison window: 2026-08-21 through 2026-08-27 inclusive, local time on each side,
compared on the 28th. A session spanning midnight counts to the day its last line falls on.

```bash
sort -k2,2 -k1,1 ~/.claude/skill-invocation.log | awk '{a[$2]=$0} END{for(s in a) print a[s]}'
```

That prints the last record per session, which is the input to steps 2 through 4.

A third value, `n/a`, means the skill is not installed on this machine at all. `no` claims
the skill was available and went unused, which is the thing being measured; a missing skill
reported as `no` would pad the failure rate with sessions that never could have invoked it.

### If your skills are named differently

The watched names are variables at the top of the script, overridable from the environment:

```json
{ "env": { "SKILL_LOG_WRITING": "write-for-humans" } }
```

`SKILL_LOG_WRITING` defaults to `writing-guidelines`, `SKILL_LOG_WORK` to
`behavioral-guidelines`. The `wg` and `bg` column names stay fixed so two installs with
different skill names still produce comparable logs.

This exists because a second install of this script does call its prose skill
`write-for-humans`, and the first version hardcoded the greps.

It reports and nothing else. No blocking, no output, exit 0 on every path including a
malformed payload or a missing transcript. About 260ms per turn on a 3MB transcript, run
asynchronously.

### Why it exists

A skill whose description does not match the task never loads, nothing errors, and the
work completes looking correct. Nothing in this repository detects that, and nothing can:
every check here verifies that files agree with each other, which is a different question
from whether a skill was reachable.

The only such failure caught so far was caught because someone asked directly. That is
one incident, not a rate. This hook exists to produce the rate before deciding whether a
blocking control is worth its friction.

### Install

```bash
ln -sfn "$REPO"/skill-invocation-log.sh ~/.claude/skill-invocation-log.sh
```

Then in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh ~/.claude/skill-invocation-log.sh",
            "timeout": 10,
            "async": true
          }
        ]
      }
    ]
  }
}
```

Requires `jq`. Writes to `~/.claude/skill-invocation.log`, which is outside this
repository and stays there.

### What it proves, and what it does not

It proves the `Skill` tool was called. It does not prove the guidance shaped the output,
and no hook can. What it converts is silent non-invocation into a recorded fact, which is
the failure mode that actually occurred.

Two limits worth knowing. The check is per session, not per task, so one invocation early
in a long session satisfies it for everything after. And the transcript path it reads is
an implementation detail rather than a documented contract, so the script falls back to a
search and then exits quietly, which means a broken version of it is invisible.

## Experience entry check

`update-knowledge` writes an experience entry unconditionally, and that entry is what
`synthesize-knowledge` counts. It is also the one output that depends entirely on the model
choosing to invoke a skill. [`kb-session-end.sh`](kb-session-end.sh) and
[`kb-session-start.sh`](kb-session-start.sh) turn a missed entry into a recorded fact.

A `SessionEnd` hook cannot ask for the entry itself. The session is over, Claude Code discards
a `SessionEnd` hook's JSON output fields including `systemMessage`, and plain stdout from one
reaches the debug log only. Nothing that hook prints is seen by anyone. So the work is split:
at session end the first script decides whether an entry was owed and queues a line, and at
the start of the next session the second script prints that queue, which for `SessionStart`
does land in the transcript as context Claude can see.

> Do not register the end script on `Stop`: that event fires after every turn.

Owed means two things held. Since the session's marker was written, the transcript gained at
least `KB_EXPERIENCE_MIN_TOOL_USES` `tool_use` blocks, and no new entry appeared directly under
`experiences/`. The marker records the tool-use count at the start and the names of the
entries that already existed. A new entry is a name the marker did not list and that this
session's transcript mentions. Comparing names means editing an old entry doesn't count as
writing one. Requiring the transcript to mention it means an entry another session wrote
meanwhile doesn't clear this one.

A `resume` or `compact` start keeps an existing marker, so work across several resumes adds
up. When the marker is gone because an earlier end of the same session removed it, the start
writes a new one. Before that, every later end of a long, resumed session went unchecked, and
`no-marker` was the most common verdict in the log. A session that wrote an entry is listed in
`banked-sessions` and is never flagged again when it ends after another resume.

A threshold that isn't a plain number of up to nine digits falls back to 20, so a typo can't
switch the check off. Markers written before this change hold no names, and for those the
check falls back to comparing file times.

### Runtime state

State lives outside the KB checkout, so the guard never writes to a versioned file:

```text
~/.claude/kb-session/
├── markers/<session-id>.start
├── banked-sessions
├── experience-debt
├── experience-debt.log
└── experience-decisions.log
```

`KB_ROOT` and `KB_SESSION_STATE_ROOT` override `~/.claude/knowledge` and
`~/.claude/kb-session`, which is what lets the tests run against a temp directory.
`KB_EXPERIENCE_MIN_TOOL_USES` sets the threshold and defaults to 20.

### Install

```bash
REPO=~/myProjects/andrei-agentic-ai-skills
ln -sfn "$REPO"/kb-session-end.sh ~/.claude/kb-session-end.sh
ln -sfn "$REPO"/kb-session-start.sh ~/.claude/kb-session-start.sh
ln -sfn "$REPO"/kb-autocommit.sh ~/.claude/kb-autocommit.sh
```

```json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [{ "type": "command", "command": "sh ~/.claude/kb-session-start.sh", "timeout": 10 }] }
    ],
    "SessionEnd": [
      { "hooks": [{ "type": "command", "command": "sh ~/.claude/kb-session-end.sh", "timeout": 10 }] }
    ]
  }
}
```

Merge those arrays with whatever is already configured rather than replacing them. Requires
`jq`; both scripts exit quietly without it.

The `timeout` of 10 is load-bearing. `SessionEnd` hooks default to a 1.5 second timeout, and
the overall budget is raised to the highest per-hook timeout set in settings files. It is one
budget for the event, shared by every `SessionEnd` hook, and timeouts on plugin hooks don't
raise it. Reading a
very large transcript can outlast the default.

### Decision log

Every evaluation appends one tab-separated row to `experience-decisions.log`:

```text
timestamp<TAB>project<TAB>tool-uses-since-marker<TAB>verdict
```

| Verdict | Meaning |
| :--- | :--- |
| `below-threshold` | The session did not reach the local cutoff. The marker stays, so later work adds to it. |
| `no-marker` | The session began before the start hook was active, or has no usable marker. |
| `flagged-no-marker` | No marker, but the session ran past five times the cutoff, so a reminder was queued anyway. |
| `entry-written` | A new entry name appeared and the transcript mentions it. |
| `already-banked` | The session wrote an entry earlier and ended again after a resume. |
| `flagged` | A qualifying session ended without such an entry, and a reminder was queued. |
| `no-payload` | The hook got no transcript or session id. |
| `bad-session-id` | The session id had characters other than letters, digits, `-` and `_`. |

The start of the next session shows at most ten queued reminders, with a count of the rest.

Skipped sessions are recorded too, so the skipping is visible rather than silent.

Two installs comparing rates should exclude `no-marker` from both halves of the fraction, the
same way `n/a` is excluded in the invocation-rate rule above: a session that began before the
hook existed could not have been measured, and scoring it as a miss pads the rate with
impossible cases. The unit is one `SessionEnd` evaluation, which is one session. Recording the
raw count rather than only the verdict is what lets either side recompute a different
threshold retroactively, so two installs never have to agree on one up front.

### About that threshold

The default is a proxy for "task of substance", and proxies drift. Measure rather than adopt
it:

```bash
cd ~/.claude/projects
for f in $(find . -name "*.jsonl"); do
  printf "%s\n" "$(grep -c '"type":"tool_use"' "$f" 2>/dev/null || echo 0)"
done | sort -rn | uniq -c
```

Two installs have now run that, and got different shapes. On this one, across 40 transcripts,
sessions fell into 0-2 tool uses and 35-264 with nothing in between, so every threshold from 3
to 34 sorted that history identically and the number was not worth tuning. On a second, busier
install the distribution was continuous with no such gap, a large share of sessions used no
tools at all, and the cutoff therefore decides which sessions get reminded rather than
inheriting an answer from the data. The lesson is that the shape is local: read your own
distribution before picking, and do not assume there is a gap to hide in.

Note that the decision log finds false positives but not false negatives. A `below-threshold`
row says a session was skipped, not whether it deserved an entry, and judging that needs the
transcript. Sample the band just under your cutoff deliberately, because misses there never
announce themselves.

Two sharper-looking signals are worse. Counting file edits instead of tool uses discards
research sessions, and one 250-call session on the first install made zero edits while being
exactly the kind of work an experience entry is for. Counting `"type":"user"` records fails
differently, since the transcript tags tool results as user messages, so a session with three
real prompts can report forty turns.

### Tests

```bash
sh -n kb-session-start.sh && sh -n kb-session-end.sh
sh test-experience-entry-guard.sh
```

[`test-experience-entry-guard.sh`](test-experience-entry-guard.sh) runs both scripts against a
temp directory via the environment overrides. It covers a below-threshold session, a
qualifying session with no entry, an archive-only entry, and a direct entry. It also covers
marker preservation across `resume`, an edited old entry, another session's entry, a new
marker after an earlier end, work adding up across resumes, a session that already wrote an
entry, bad threshold values, an old-format marker, and the ten-line cap. A distilled entry moved into `experiences/archive/` does not satisfy the requirement, since it
is not a new entry. A new distillation file there does, under the same two tests (new since
the marker, named in the transcript): that is how a session whose only work was a
`synthesize-knowledge` run banks.


## KB maintenance check

The experience entry check catches a session that did work and recorded nothing. It says
nothing about the other half of the lifecycle: the periodic passes that distill accumulated
entries and re-verify pages against the code. `synthesize-knowledge` and `check-knowledge`
both carry "when to run" triggers, but nothing evaluates them unless a session thinks to -
and a count of 57 entries against a threshold of 5 is what happens when none does.
[`kb-maintenance-check.py`](kb-maintenance-check.py) is a `SessionStart` hook that evaluates
both skills' triggers and prints JSON when either is due: a `systemMessage` that you see, and
`hookSpecificOutput.additionalContext` that tells the model the decision is yours. It used to
print a plain context line, which the model ignored in practice (2026-11-07). Silence means
nothing is due.

Triggers, in priority order - `synthesize-knowledge` fires first: its count triggers
(`experiences/` entries directly in the directory, archive/ excluded; `learnings.md` length)
and its INDEX.md `Last synthesized` age trigger. If none fire, `check-knowledge` fires on its
INDEX.md `Last verified` age trigger. The numeric thresholds live in the two skills' own
"when to run" sections and nowhere else - this hook mirrors them in code, so if one changes
there, change it here in the same change. INDEX.md is read from `knowledge/INDEX.md` first,
falling back to the KB root (either layout). Only a plain `YYYY-MM-DD` stamp parses; a
datetime stamp is reported as missing and a future-dated one as a typo. The template
`never` stamp nags on this install (the work install exempts it - a deliberate split).

The script stays silent when `experiences/` does not exist (no knowledge checkout on this
machine) and when the knowledge base is empty - a fresh install whose template dates read
`never` has nothing to maintain until the first entry lands, and nagging an empty base on
every start would train the noise to be ignored. Requires `python3`.

### Install

```bash
REPO=~/myProjects/andrei-agentic-ai-skills
ln -sfn "$REPO"/kb-maintenance-check.py ~/.claude/kb-maintenance-check.py
```

```json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [{ "type": "command", "command": "python3 ~/.claude/kb-maintenance-check.py", "timeout": 10 }] }
    ]
  }
}
```

Merge the array with whatever is already configured rather than replacing it, and restart
Claude Code after changing hook registrations.

### Tests

```bash
sh -n kb-maintenance-check.py 2>/dev/null || python3 -m py_compile kb-maintenance-check.py
sh test-kb-maintenance-check.sh
```

[`test-kb-maintenance-check.sh`](test-kb-maintenance-check.sh) runs the script against a temp
directory via `KB_ROOT`, covering the absent checkout, the empty base with template dates, the
first entry with `never` dates, a datetime stamp read as missing, the three synthesize
triggers, the check trigger, and the everything-current silence.


## Knowledge base auto-commit

The knowledge base is the one thing here with no copy anywhere else. Every session that
writes to it leaves the working tree dirty, and a backup that depends on someone
remembering to commit is a backup that quietly stops being current.
[`kb-autocommit.sh`](kb-autocommit.sh) is a `SessionEnd` hook that stages, commits and
pushes `~/.claude/knowledge` when a session ends, and does nothing at all when the tree is
clean.

This assumes the knowledge base is itself a git repository with a remote. Mine is private,
and the split described under [what stays out of the symlinks](#what-deliberately-stays-out-of-the-symlinks)
is exactly why it has to be a separate one: this repository carries the scaffold and the
conventions, that one carries the notes.

### Files it will not push

A first line reading `<!-- internal-only: do not extract -->` keeps a file out of every
commit. Held-back files are named in the commit body, so the exclusion is visible in
`git log` rather than only in the script.

That is this install's answer, not the rule. The [`raw/` convention](knowledge/raw/README.md)
forbids promoting, quoting, publishing, and handing off marked material, and leaves it to
each install to decide and state whether such files may go to an explicitly approved private
backup. Mine says no, which costs nothing here because there are no marked files, and means
an unattended push cannot be the thing that quietly widens the rule. A second install of
this setup answers yes for its own approved remote, which is equally conformant.

The check reads the first line only. A whole-file grep matches the marker where it appears
in prose - this README does it twice - and would hold back files nobody meant to mark.

Two more cases stop the run with a notice instead of committing:

- A file name that looks like a credential: containing `credentials` or `secret`, ending in
  `.pem`, `.key`, `.p12` or `.pfx`, or a `.env` file. New, changed, and committed-but-unpushed
  files are all checked, including ones a later commit deleted, because a push publishes every
  commit. Nothing is committed or pushed until the file is gone.
- Files already staged by hand. That's someone's work in progress, so the hook leaves it for
  them to commit.

### Install

```bash
REPO=~/myProjects/andrei-agentic-ai-skills
ln -sfn "$REPO"/kb-autocommit.sh ~/.claude/kb-autocommit.sh
```

```json
{
  "hooks": {
    "SessionEnd": [
      { "hooks": [
        { "type": "command", "command": "sh ~/.claude/kb-session-end.sh", "timeout": 10 },
        { "type": "command", "command": "sh ~/.claude/kb-autocommit.sh", "timeout": 30 }
      ] }
    ]
  }
}
```

Order matters only if a hook before it writes into the knowledge base; put this one last.
The 30 second timeout is there because a push crosses the network, and because
`SessionEnd`'s budget rises to the highest per-hook timeout configured. That budget is shared
by every `SessionEnd` hook, so time another hook spends comes out of this one's. `GIT_TERMINAL_PROMPT`
is forced off inside the script: a hook that blocks on a credential prompt hangs session
exit rather than failing.

### What the messages say

`SessionEnd` hands a hook almost nothing to describe a session with - `cwd`, a session id, a
transcript path. Written from that alone, every message reads the same and the log stops
being history.

The diff is the better source, and one file in it is better still. `update-knowledge` writes
an experience entry whose first line names the work in the session's own words, so that
becomes the subject when one was added. Otherwise the subject is built from what changed:
`Add <page>` for new files, `Update <page>` for edits. The body carries the project, a
diffstat, and a count of lines added to `learnings.md` and `gotchas.md`, since a line landing
in either is the point of the exercise. Held-back files are named last.

A log of `Session notes from IdeaProjects` is a backup. A log of
`The retry ordering bug and what it hid` is history, and it costs about twenty lines of shell
to get the second one.

### Where it will push

An unattended push means nobody is at the keyboard to notice that `origin` now points
somewhere else. The script checks the destination rather than assuming it. With
`KB_APPROVED_REMOTE` set, `origin` must be exactly that URL. Otherwise `KB_REMOTE` pins it,
or the first run records whatever `origin` is and every later run must match. A `pushurl` on
`origin` is always refused, because `git push` writes to every pushurl and `get-url` shows
only the first. The KB must be on `main`, tracking `origin/main`, with no unmerged files. A
failed check commits nothing, so the next run after a fix commits it all.

The pin lives at `~/.claude/kb-session/remote.pin`, outside the repository, so a clone made
elsewhere pins itself rather than inheriting an expectation from the machine it came from.

This exists because two installs of this setup ended up with identically named repositories
under different accounts, both pushing automatically. Checking the remote costs four lines
and the failure it prevents is not one you would notice afterwards.

Before committing, the script fetches `origin/main`, with one retry, and fast-forwards when
another machine pushed first. A KB that has diverged is left for you to merge.

### Per-machine settings

The four KB hook scripts (`kb-autocommit.sh`, `kb-session-start.sh`, `kb-session-end.sh`,
`kb-maintenance-check.py`) are the same file on every install. What differs per machine
comes from the environment or from `~/.claude/kb-hooks.env` (`KB_HOOKS_ENV` moves it), a
plain `KEY=value` file the shell hooks source and the Python check parses:

| Setting | Effect |
|---|---|
| `KB_APPROVED_REMOTE` | The only URL `origin` may have. Unset: the pin above. |
| `KB_STAGE_PATHS` | Space-separated top-level paths that may be committed. Any other changed path, in the tree or in an unpushed commit, stops the run. Unset: everything is staged. |
| `KB_SESSION_END_AUTOCOMMIT=1` | `kb-session-end.sh` runs the commit itself, after its own work, instead of a separate `SessionEnd` hook. |
| `KB_SAFE_PATH=1` | Run with a system-only `PATH`. |
| `KB_NEVER_STAMP_DUE=0` | A template `Last synthesized: never` stamp is not due. |
| `KB_AUTOCOMMIT_NETWORK_TIMEOUT`, `KB_AUTOCOMMIT_STALE_LOCK_SECONDS`, `KB_EXPERIENCE_MIN_TOOL_USES` | As described in the sections here. |

With the file absent, the defaults are this repository's own install.

### When it fails

`SessionEnd` output reaches nobody, so the script cannot report anything itself. It appends
to `~/.claude/kb-session/autocommit.log`, one line per run, recording the pushed SHA or what
went wrong. Every failure - a failed or timed-out push, a refused remote, a failed commit -
also appends a line to `~/.claude/kb-session/autocommit-notice`, starting with a short code
such as `push-failed` or `skipped-remote`. [`kb-session-start.sh`](kb-session-start.sh)
prints that into the next session as "Knowledge base backup needs attention", moves it to
`autocommit-notice.log`, and clears it. A read-only KB, as in an A/B study batch, is
skipped with a log line and no notice. The start hook also trims each state log to its
last 2000 lines once it passes 4000.

Only a successful push clears a notice. A later run with nothing to do leaves it, so a
failure is always shown once even if the next run happens to be quiet. If the state
directory itself cannot be written, the script writes `~/.claude/kb-autocommit-notice`
instead; the start hook prints that one every session until the directory works again.

A failed push is self-healing in the ordinary case, because a run whose tree is clean still
attempts the push when local commits are ahead of the remote. Without that the backlog would
wait for the next session that happened to edit the knowledge base, which is exactly the
session where nobody is thinking about the backup.

Each network call is capped at 8 seconds (`KB_AUTOCOMMIT_NETWORK_TIMEOUT`), and the push has a
stall check on top. Two fetches, the pause between them and a push must fit under the hook's
30 second timeout: a push killed by Claude Code instead never reaches the log or the notice.

### Two sessions ending together

A lock directory, `~/.claude/kb-session/autocommit.lock`, keeps two runs from committing the
same files or racing each other's push. The second run logs that it was skipped and leaves no
notice, because the first one is doing the backup. A lock older than 120 seconds
(`KB_AUTOCOMMIT_STALE_LOCK_SECONDS`) was left by a killed run and is taken over. A zero or
non-numeric value for either setting stops the run with a notice rather than guessing.

### Test

```bash
sh test-kb-autocommit.sh
```

[`test-kb-autocommit.sh`](test-kb-autocommit.sh) runs the script against a throwaway
knowledge base with a local bare remote: commit and push, the internal-only hold-back, live
and stale locks, bad settings, a hung push, a failed push and its recovery, the start hook
printing and clearing notices, the fallback notice, and the session-id checks in both
session hooks.

## UpNote MCP server

[`mcp-servers/upnote-mcp`](https://github.com/andreiGl/upnote-mcp) connects Claude Code, Claude Desktop and Codex to the
UpNote desktop app on macOS. The folder is a git submodule pointing at [its own
repo](https://github.com/andreiGl/upnote-mcp), where the server now lives; clone this repo with
`--recurse-submodules` to get it. Both clients can search and read notes, create formatted and tagged
notes, edit a note, add to its end, move it to another notebook, turn a heading into a
collapsible section, change its tags, move notes to Trash and back, and open notes in the app.
UpNote can't change a note in place, so an edit creates a checked new version and only then
moves the original to Trash. Text sent to UpNote is cleaned of anything that could run code,
load remote content or change other notes. Setup, tools and limits are in
[its README](https://github.com/andreiGl/upnote-mcp).

The same server exposes sixteen tools to both clients, using separate client registrations
and their normal approval rules. Rebuild/trash operations use shared per-note locks and
pending markers across server processes, so a second client or restarted server can detect
an uncertain rebuild before dispatching another copy. A create is still not idempotent;
read the result before retrying an uncertain operation.

Local validation covered both clients' CLI and desktop sessions, disposable real notes,
and synthetic failure cases. The open-in-app fix was visually verified for a restored
note in a notebook; `sent=true` alone confirms link dispatch. Unfiled and Trash navigation
branches have synthetic coverage. See [tests](https://github.com/andreiGl/upnote-mcp/blob/main/docs/TESTING.md) and
[shared operation state](https://github.com/andreiGl/upnote-mcp/blob/main/docs/DESIGN.md).

## License

MIT - see [LICENSE](LICENSE).

## Status line

[`statusline-command.sh`](statusline-command.sh) renders two lines below the prompt:

```
🤖 Claude Opus 5 | ⚡ high | 🧠 40% | ⏱️ 5h ████░░░░░░ 42% resets 3:15PM
📁 my-repo | 🌳 no worktree | 🌿 feature-branch +2 ~1
```

**Line 1:** model, effort level, context window used, and 5-hour rate limit with a bar
that runs green → yellow → red as it fills. The 7-day limit is implemented but
commented out.

**Line 2:** repo name, worktree name, and branch with staged (`+N`) and modified
(`~N`) counts.

Install:

```bash
cp andrei-agentic-ai-skills/statusline-command.sh ~/.claude/
```

Then in `~/.claude/settings.json`:

```json
{
  "statusLine": {
    "type": "command",
    "command": "sh ~/.claude/statusline-command.sh"
  }
}
```

Requires `jq` and `git` on `$PATH`.

## KB actions band (plugin)

`hooks/kb-actions/` is a Claude Code function-hook plugin ("mod"): a due-only band
above the prompt that lists what the knowledge base owes, each item a button that
queues the fixing skill. Nothing shows when nothing is due.

```
KB: !! 24 tools, no entry yet - run update-knowledge   ~ 3 KB uncommitted - commit
```

Actions mirror the maintenance thresholds (the skills' "When to run" sections own them) and read both KB layouts - nested `knowledge/INDEX.md`
and flat `INDEX.md`. Urgency rides on a colored marker (`!!` red, `~` amber) beside
each plain button; pressing queues the skill's prompt as your next turn.

Install as a plugin (works on Claude Code 2.1.275+):

```
/plugin install andrei-personal --marketplace andreiGl/andrei-agentic-ai-skills
```

## Mods

Four more function-hook plugins live under `mods/`, each its own plugin in the same
marketplace, so you install only the ones you want. They were built on Claude Code
2.1.299; the mod API is early access and moves between releases.

| Mod | What it does |
| :--- | :--- |
| [`session-keeper`](mods/session-keeper) | Two rows above the prompt. The first: a countdown until the prompt cache goes cold (window read from the transcript, 60 min by default), 5-hour and weekly usage, the session's API-equivalent cost, and what the next message costs if the cache expires. The second: context fill, a warning when quality may start to slip, and buttons for a new session with a handoff brief (`1`) or a fresh one (`2`). Notifies 5 minutes before the cache goes cold. Commands: `/cache-ttl`, `/autohandoff`, `/handoff`, `/session-keeper show\|hide cache\|context`. |
| [`plan-progress`](mods/plan-progress) | A side panel for multi-step work and `/goal`: the goal, the phase (researching, planning, building, testing, auditing), a checklist from Claude's task list, a progress bar and elapsed time, plus an All tasks tab listing other sessions' goals. Plays a short chime when a turn ends. Command: `/plan-progress [all\|sound on\|sound off]`. |
| [`self-critique`](mods/self-critique) | `/critique` opens a side panel reviewing Claude's last response: a verdict (Strong, Mixed, Weak), a summary, strengths, and flaws, each with a fix and a Make this fix button. Rerun, Auto on/off, and a reviewer picker (same as session, Opus, Sonnet, Haiku). |
| [`collision-guard`](mods/collision-guard) | For several sessions in one folder. Before Claude edits a file another session changed in the last 30 minutes, it asks: Proceed, Move to a worktree, Cancel, or type your own answer. A banner lists the other sessions, what each is working on, and whether it is in progress, waiting or done. |

Install any of them by name:

```
/plugin install session-keeper --marketplace andreiGl/andrei-agentic-ai-skills
/plugin install plan-progress --marketplace andreiGl/andrei-agentic-ai-skills
/plugin install self-critique --marketplace andreiGl/andrei-agentic-ai-skills
/plugin install collision-guard --marketplace andreiGl/andrei-agentic-ai-skills
```

In the desktop app, install from a terminal (`claude plugin install <mod> --marketplace
andreiGl/andrei-agentic-ai-skills`): desktop sessions load plugins installed at the user
scope. Listing a mod's folder in `CLAUDE_CODE_PLUGIN_DIRS` loads it in the terminal but
not in desktop sessions.

Every band here, the KB actions band included, keeps what other mods draw beneath it,
so they stack instead of hiding each other.

Things to know:

- **macOS assumed.** The desktop app has no terminal notifications, so the cache warning
  falls back to `osascript`; the chime falls back to `afplay`.
- **Prices are fixed.** `session-keeper` prices the cold-cache message from a table of list
  prices in [`mods/session-keeper/hooks/logic.ts`](mods/session-keeper/hooks/logic.ts),
  current on 2026-10-06. Bedrock and Vertex price differently.
- **Files they write:** handoff briefs in `~/.claude/handoffs/`; one record per session in
  `~/.claude/plan-progress/` and `~/.claude/collision-guard/<project>/`, which is how
  sessions see each other.

Run a mod's tests from its own folder:

```bash
claude plugin test mods/session-keeper
```

Run from the repo root, `claude plugin test .` also collects the mods' tests and runs
them against the root plugin, so their drawing tests fail there. The KB actions band's
tests are the ones to read in that run.

## Session hooks

Scripts under `hooks/` that register in `~/.claude/settings.json`:

| Script | Event | What it does |
| :--- | :--- | :--- |
| [`pre-compact-snapshot.sh`](hooks/pre-compact-snapshot.sh) | PreCompact | Snapshots the transcript and extracts in-flight state before compaction rewrites context |
| [`compact-restore-note.sh`](hooks/compact-restore-note.sh) | SessionStart (compact) | Injects the snapshot pointer into the post-compact session |
| [`notify-popup.sh`](hooks/notify-popup.sh) | Notification | macOS popup naming the session that needs attention; optional toast |
| [`toast/`](hooks/toast) | - | Source for a Claude-styled toast binary; build with `swiftc -o Toast Toast.swift` |
