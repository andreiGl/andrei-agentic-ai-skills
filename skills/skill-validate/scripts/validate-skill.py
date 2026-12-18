#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Validate a Claude Code agent skill directory.

Checks YAML frontmatter validity, required fields, naming conventions,
file layout, and whether external tools the skill invokes are declared for
the reader. Exits 0 on success (or warnings only), 1 on failure.

Usage:
  uv run scripts/validate-skill.py <skill-directory>
  uv run scripts/validate-skill.py ~/.claude/skills/my-skill

Options:
  --help          Show this help message and exit
  --json          Output results as JSON instead of human-readable text
  --list-tools    Print every external tool detected and whether it is
                  declared, then exit. Use to debug a dependency warning.

A file that quotes commands it does not actually run can opt out of the
dependency scan with the marker `skill-validate: ignore-dependency-scan`
anywhere in it. This file carries that marker, since its own tool table names
every command it looks for.

skill-validate: ignore-dependency-scan
"""

import json
import os
import re
import sys

# ANSI colors - suppressed only when NO_COLOR is set (https://no-color.org/).
# Never gate on isatty(): Claude's Bash tool is not a TTY so isatty() always
# returns False and colors are silently suppressed.
_COLOR = os.environ.get("NO_COLOR") is None
RED    = "\033[31m" if _COLOR else ""
YELLOW = "\033[33m" if _COLOR else ""
GREEN  = "\033[32m" if _COLOR else ""
BOLD   = "\033[1m"  if _COLOR else ""
RESET  = "\033[0m"  if _COLOR else ""

try:
    import yaml
except ImportError:
    print(
        "ERROR: PyYAML is required for skill validation.\n"
        "Run this script with: uv run validate-skill.py <skill-directory>",
        file=sys.stderr,
    )
    sys.exit(2)

# Spec-defined frontmatter fields (unknown fields trigger a warning, not an error)
KNOWN_FIELDS = frozenset(
    {
        "name",
        "description",
        "when_to_use",
        "argument-hint",
        "arguments",
        "disable-model-invocation",
        "user-invocable",
        "allowed-tools",
        "model",
        "effort",
        "context",
        "agent",
        "hooks",
        "paths",
        "shell",
        "license",
        "compatibility",
        "metadata",
    }
)


# External tools a skill may shell out to that are NOT present on a stock
# developer machine. Deliberately excludes tools every Unix box already has
# (git, curl, grep, python3, bash) - declaring those is noise.
#
# Keys are display names; values are extra regexes beyond the standard
# command-position match built by _tool_patterns (aliases, shebangs, env vars).
EXTERNAL_TOOLS: dict[str, list[str]] = {
    "uv": [r"#!/usr/bin/env (?:-S )?uvx?(?: |$)", r"\buvx?\b(?= run| pip| sync| tool)"],
    "gh": [],
    "gcloud": [r"CLOUDSDK_CORE_ACCOUNT="],  # skill-validate: ignore-dependency-scan
    "kubectl": [],
    "mvn": [],
    "docker": [],
    "jq": [],
    "yq": [],
    "forge": [],
    "minikube": [],
    "kubens": [],
    "mkcert": [],
    "helm": [],
    "terraform": [],
    "aws": [],
    "az": [],
    "npm": [],
    "npx": [],
    "deno": [],
    "node": [],
    "rg": [],
    "psql": [],
    "mysql": [],
    "sqlcmd": [],
    "ldapsearch": [],
    "codefresh": [],
}

# Wrappers and env-var assignments that may sit between the start of a command
# and the tool itself: `sudo gh ...`, `GH_DEBUG=api gh ...`, `time docker ps`,
# `xargs kubectl delete`, `do kubectl delete` inside a loop body.
_WRAPPER = (
    r"(?:(?:sudo|env|time|exec|nohup|xargs|command|then|do|else|watch|"
    r"[A-Za-z_][A-Za-z0-9_]*=[^\s]*)[ \t]+(?:-[^\s]+[ \t]+)*)*"
)

# Where a command can begin: start of line (allowing indentation, a markdown
# bullet, or a `$ ` prompt), after a shell operator, or inside a substitution.
_CMD_START = r"(?:^[ \t]*(?:[-*][ \t]+)?(?:\$[ \t]+)?|[;|&][ \t]*|\$\(|\(\s*)"


def _tool_patterns(tool: str) -> list[str]:
    """Regexes that mean "this file runs `tool`", for scanning code regions."""
    return [
        # Shell command position, allowing sudo/env-prefix/loop-keyword wrappers.
        # The tool must be followed by an argument, not an assignment or an
        # operator - `node = 1` is a Python variable, not an invocation.
        rf"{_CMD_START}{_WRAPPER}{re.escape(tool)}(?=[ \t]+(?![=:]|[-+*/|&<>]?=))",
        # Python/JS list-form invocation: subprocess.run(["gcloud", ...]). skill-validate: ignore-dependency-scan
        # The tool must open the list, and a runner must be named on the same line -
        # otherwise any list of strings that happens to contain a tool's name
        # (a table of supported database types, say) would match.
        rf"""(?:subprocess|Popen|check_output|check_call|spawn|execv?p?e?|"""
        rf"""run|exec)\w*\([^)\n]*\[[ \t]*["']{re.escape(tool)}["']""",
        # An existence check is as good as an invocation for the reader.
        rf"(?:command -v|which)[ \t]+{re.escape(tool)}\b",
    ] + EXTERNAL_TOOLS[tool]


# A line containing this marker is skipped by the dependency scan. Needed when a
# file quotes a command it does not run - a reference doc showing sample log
# output, or this validator's own tool table. Deliberately line-scoped: a
# file-wide skip would silently exempt everything added to the file later, and
# any file that merely *documents* the marker would exempt itself.
DEPENDENCY_SCAN_OPT_OUT = "skill-validate: ignore-dependency-scan"

# Headings under which a skill may declare what it needs. Matched against
# markdown heading text in SKILL.md and README.md. A suffix needs punctuation,
# so explanatory headings such as "Dependency declaration checks" do not count.
# "Setup"/"Installation" are deliberately absent: a workflow step named Setup
# would let a command declare itself just by being the thing the step runs.
_DECLARATION_HEADING_RE = re.compile(
    r"^(?:prerequisites?|requirements?|dependencies|external tools|you will need|before you start)"
    r"(?:\s*(?::|-|\().*)?$",
    re.IGNORECASE,
)

_SKIP_SUFFIXES = (".pyc", ".png", ".jpg", ".jpeg", ".gif", ".gz", ".zip", ".pdf", ".ico")

_FENCE_RE = re.compile(r"^[ \t]*(?:```|~~~)")


def _code_regions(text: str, is_markdown: bool) -> str:
    """Return only the parts of ``text`` where a command could actually live.

    In markdown that means fenced code blocks, indented code blocks, and inline
    code spans - prose is never an invocation, so scanning it is what produces
    false positives like "docker images are large" or a table cell quoting a
    command it is documenting. Non-markdown files are code throughout.

    Lines carrying the opt-out marker are dropped in both cases.
    """
    kept: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if DEPENDENCY_SCAN_OPT_OUT in line:
            continue
        if not is_markdown:
            kept.append(line)
            continue
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or re.match(r"^(?: {4,}|\t)\S", line):
            kept.append(line)
        else:
            # Inline code spans only - each becomes its own line so a span
            # cannot be glued to its neighbour and read as one command.
            kept.extend(re.findall(r"`([^`\n]+)`", line))
    return "\n".join(kept)


def _iter_source_files(skill_dir: str):
    """Yield (relative path, scannable text) for every file a tool may be run from."""
    for sub in ("SKILL.md", "README.md", "scripts", "references", "assets", "templates"):
        root = os.path.join(skill_dir, sub)
        paths = [root] if os.path.isfile(root) else [
            os.path.join(dirpath, f)
            for dirpath, _, files in os.walk(root)
            for f in files
        ]
        for path in sorted(paths):
            if not os.path.isfile(path) or path.endswith(_SKIP_SUFFIXES):
                continue
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except (OSError, UnicodeDecodeError):
                continue
            rel = os.path.relpath(path, skill_dir)
            # README.md is the declaration surface, not a place the skill runs
            # things - scan it only so its own code blocks are not a blind spot.
            yield rel, _code_regions(text, path.endswith(".md"))


def _declaration_sections(markdown: str) -> list[str]:
    """Return the prose of each section whose heading names what the skill needs.

    A section runs to the next heading at the same or a shallower level. Lines
    inside fenced code blocks are ignored for both purposes: a `# comment` in a
    bash block is not a markdown heading (mistaking one for a heading opens a
    capture no later heading can close), and a command quoted inside a
    Prerequisites section must not count as its own declaration.
    """
    chunks: list[str] = []
    capture_depth = None
    in_fence = False
    for line in markdown.splitlines():
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            depth = len(heading.group(1))
            text = heading.group(2).casefold()
            if _DECLARATION_HEADING_RE.match(text):
                capture_depth = depth
                chunks.append(line)
                continue
            if capture_depth is not None and depth <= capture_depth:
                capture_depth = None
        if capture_depth is not None:
            chunks.append(line)
    return chunks


def _declaration_text(skill_dir: str, skill_md: str, frontmatter: dict) -> str:
    """Collect every place a dependency declaration counts as visible.

    That is: the ``compatibility`` frontmatter field, any SKILL.md section whose
    heading names prerequisites/requirements/dependencies, and the same sections
    of README.md - the human-facing surface, where a plain prose mention is
    enough. README prose outside such a section does not count: a reader
    checking what to install looks under a heading, not in the narrative.
    """
    chunks = [str(frontmatter.get("compatibility", ""))]
    chunks += _declaration_sections(skill_md)

    readme = os.path.join(skill_dir, "README.md")
    if os.path.isfile(readme):
        try:
            with open(readme, encoding="utf-8") as f:
                chunks += _declaration_sections(f.read())
        except (OSError, UnicodeDecodeError):
            pass

    return "\n".join(chunks)


# A declaration that says the skill does NOT need something is not a declaration.
_NEGATED = re.compile(
    r"\b(?:no|not|never|without|isn'?t|aren'?t|doesn'?t|don'?t|cannot|can'?t)\b"
    r"[^.\n]{0,60}$"
)


def detect_dependencies(
    skill_dir: str, skill_md: str, frontmatter: dict
) -> tuple[dict[str, list[str]], set[str]]:
    """Return (tool -> files that invoke it, set of tools already declared)."""
    used: dict[str, list[str]] = {}
    for rel_path, text in _iter_source_files(skill_dir):
        for tool in EXTERNAL_TOOLS:
            if any(
                re.search(p, text, re.MULTILINE) for p in _tool_patterns(tool)
            ):
                used.setdefault(tool, []).append(rel_path)

    declared_text = _declaration_text(skill_dir, skill_md, frontmatter)
    declared = set()
    for tool in EXTERNAL_TOOLS:
        for match in re.finditer(
            rf"(?<![\w-]){re.escape(tool)}(?![\w-])", declared_text, re.IGNORECASE
        ):
            before = declared_text[: match.start()].rsplit("\n", 1)[-1]
            if not _NEGATED.search(before.casefold()):
                declared.add(tool)
                break
    return used, declared


def usage():
    print(__doc__.strip())
    sys.exit(0)


def _read_frontmatter(skill_file: str) -> tuple[str, dict]:
    """Return (full SKILL.md text, parsed frontmatter mapping).

    The mapping is empty when the frontmatter is missing or malformed -
    ``validate`` reports that as an error in its own right, so callers that only
    need the fields (such as ``--list-tools``) can proceed without duplicating
    the delimiter handling.
    """
    with open(skill_file, encoding="utf-8") as f:
        content = f.read()
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return content, {}
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            try:
                parsed = yaml.safe_load("\n".join(lines[1:i]))
            except yaml.YAMLError:
                return content, {}
            return content, parsed if isinstance(parsed, dict) else {}
    return content, {}


def validate(skill_dir: str) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Empty errors list means valid."""
    errors: list[str] = []
    warnings: list[str] = []
    skill_dir = os.path.expanduser(skill_dir)
    skill_file = os.path.join(skill_dir, "SKILL.md")

    # -- File structure checks ------------------------------------------

    if not os.path.isdir(skill_dir):
        return [f"Directory does not exist: {skill_dir}"], warnings

    dir_name = os.path.basename(os.path.normpath(skill_dir))

    # Directory name format
    if not re.match(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$", dir_name) or "--" in dir_name:
        errors.append(
            f"Directory name '{dir_name}' is invalid - must be lowercase letters, "
            "numbers, and single hyphens, no leading/trailing/consecutive hyphens"
        )

    # Compare the directory entry because isfile() ignores case on default macOS volumes.
    entries = os.listdir(skill_dir)
    if not os.path.isfile(skill_file) or "SKILL.md" not in entries:
        candidates = [f for f in entries if f.lower() == "skill.md"]
        if candidates:
            errors.append(
                f"Found '{candidates[0]}' but file must be exactly 'SKILL.md' (uppercase)"
            )
        else:
            errors.append("Missing SKILL.md file")
        return errors, warnings

    with open(skill_file) as f:
        content = f.read()
    lines = content.splitlines()

    # -- Frontmatter delimiters -----------------------------------------

    if not lines or lines[0].strip() != "---":
        errors.append("Line 1 must be '---' (frontmatter opening delimiter)")
        return errors, warnings

    close_idx = None
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            close_idx = i
            break

    if close_idx is None:
        errors.append("No closing '---' found for frontmatter")
        return errors, warnings

    # -- YAML parsing (primary source of truth for all field checks) ----

    fm_text = "\n".join(lines[1:close_idx])

    try:
        parsed = yaml.safe_load(fm_text)
    except yaml.YAMLError as exc:
        errors.append(f"Frontmatter is not valid YAML: {exc}")
        return errors, warnings

    if not isinstance(parsed, dict):
        errors.append(
            f"Frontmatter is not a YAML mapping (got {type(parsed).__name__})"
        )
        return errors, warnings

    # -- Required field: name -------------------------------------------

    name_val = parsed.get("name")
    if name_val is None:
        errors.append("Missing required 'name' field in frontmatter")
    elif not isinstance(name_val, str):
        errors.append(f"name must be a string (got {type(name_val).__name__})")
    else:
        if not re.match(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$", name_val):
            errors.append(
                f"name '{name_val}' is invalid - must be lowercase letters, numbers, "
                "and single hyphens, no leading/trailing hyphens"
            )
        if "--" in name_val:
            errors.append(f"name '{name_val}' contains consecutive hyphens")
        if len(name_val) > 64:
            errors.append(
                f"name '{name_val}' exceeds 64-character limit ({len(name_val)} chars)"
            )
        if name_val != dir_name:
            errors.append(
                f"name '{name_val}' does not match directory name '{dir_name}'"
            )

    # -- Required field: description ------------------------------------

    desc_val = parsed.get("description")
    if desc_val is None:
        errors.append("Missing required 'description' field in frontmatter")
    elif not isinstance(desc_val, str):
        errors.append(f"description must be a string (got {type(desc_val).__name__})")
    else:
        desc_text = desc_val.strip()
        if not desc_text:
            errors.append("description is present but empty")
        elif len(desc_text) > 1024:
            errors.append(
                f"description exceeds 1024-character limit ({len(desc_text)} chars)"
            )

        # --- Description quality warnings ---

        # 1. Length over the recommended target
        if len(desc_text) > 600:
            warnings.append(
                f"description is {len(desc_text)} chars - target is 300-600. "
                "Common causes: exhaustive trigger-phrase lists, behavioral rules "
                "(\"Do NOT invoke\", \"Invoke manually with /...\"), or implementation "
                "details that belong in the skill body. Trim to representative examples only."
            )

        # 2. Phrase-inventory smell: 5+ quoted strings
        quoted_phrases = re.findall(r'"[^"]{5,60}"', desc_text)
        if len(quoted_phrases) >= 5:
            warnings.append(
                f"description contains {len(quoted_phrases)} quoted trigger phrases - "
                "an exhaustive inventory adds noise and is harder to maintain. "
                "Keep 2-4 representative examples; the model handles fuzzy matching."
            )

        # 3. Behavioral rules that belong in the body
        behavioral_patterns = [
            (r'\bDo NOT invoke\b', '"Do NOT invoke" rules'),
            (r'Invoke manually with\s+/', '"Invoke manually with /..." invocation notes'),
            (r'\bRefuses to run\b', '"Refuses to run" runtime-behavior notes'),
        ]
        for pat, label in behavioral_patterns:
            if re.search(pat, desc_text, re.IGNORECASE):
                warnings.append(
                    f"Possible body content in description: {label} belong in the skill "
                    "body, not the description."
                )
                break  # one warning per skill is enough

    # -- Optional field: allowed-tools ----------------------------------

    if "allowed-tools" in parsed:
        tools_val = parsed["allowed-tools"]
        if not isinstance(tools_val, str):
            errors.append(
                f"allowed-tools must be a space-separated string (got {type(tools_val).__name__})"
            )
        elif not tools_val.strip():
            errors.append(
                "allowed-tools is declared but empty - remove it or list tools"
            )

    # -- Other optional open-standard fields ----------------------------

    for field in ("license", "compatibility"):
        if field in parsed and not isinstance(parsed[field], str):
            errors.append(f"{field} must be a string (got {type(parsed[field]).__name__})")

    compatibility = parsed.get("compatibility")
    if isinstance(compatibility, str) and len(compatibility) > 500:
        errors.append(f"compatibility exceeds 500-character limit ({len(compatibility)} chars)")

    if "metadata" in parsed and not isinstance(parsed["metadata"], dict):
        errors.append(f"metadata must be a mapping (got {type(parsed['metadata']).__name__})")

    # -- Unknown frontmatter fields (warn, not fail) --------------------

    unknown = sorted(set(parsed.keys()) - KNOWN_FIELDS)
    if unknown:
        warnings.append(
            f"Unknown frontmatter field(s) not in spec: {', '.join(unknown)}"
        )

    # -- Body checks ----------------------------------------------------

    body = "\n".join(lines[close_idx + 1 :]).strip()
    if not body:
        errors.append(
            "No instruction body after frontmatter - SKILL.md needs content"
        )

    # -- AskUserQuestion markdown-in-question check (warn, not fail) ---
    # Heuristic: when the skill instructs Claude to show a summary inside
    # an AskUserQuestion question string, authors sometimes use **bold**
    # labels (e.g. "**Name**: value").  AskUserQuestion does not render
    # markdown - those show as raw syntax in the UI.
    #
    # Strategy: look for "AskUserQuestion" on a line, then scan the next
    # 11 lines for **word**: patterns that look like bold field labels in a
    # question-string summary block.  Skip the trigger line itself (it
    # contains `AskUserQuestion` as a tool reference, not question text).
    # Only flag lines that contain **word** adjacent to a colon or inside
    # a quoted context - this avoids prose like "**Important:**" in
    # surrounding instructions.
    body_lines = lines[close_idx + 1 :]
    # Match lines like "- **Name**: value" or "- **Image**: ..." that look
    # like bullet-list summary items using bold labels in question text.
    # The leading dash (possibly indented) distinguishes these from prose
    # lines like "**Important:** ..." which are instruction text, not
    # question-string content.
    bold_summary_item = re.compile(r'^\s*-\s+\*\*[^*]+\*\*\s*:')
    for i, line in enumerate(body_lines):
        if "askuserquestion" in line.lower():
            window = body_lines[i + 1 : i + 12]
            for wline in window:
                if bold_summary_item.search(wline):
                    warnings.append(
                        "Possible **bold** markdown in AskUserQuestion question text "
                        f"(line: {wline.strip()!r}) - AskUserQuestion does not render "
                        "markdown; use plain Label: value text in question strings"
                    )
                    break  # one warning per AskUserQuestion occurrence

    # -- Undeclared external dependencies (warn, not fail) --------------
    # A skill that shells out to a tool the reader may not have installed must
    # say so somewhere they will look: the compatibility frontmatter field, a
    # Prerequisites/Requirements section, or README.md.

    used_tools, declared_tools = detect_dependencies(skill_dir, content, parsed)
    undeclared = sorted(set(used_tools) - declared_tools)
    if undeclared:
        detail = "; ".join(
            f"{tool} (in {', '.join(sorted(set(used_tools[tool])))})"
            for tool in undeclared
        )
        warnings.append(
            f"Undeclared external tool dependency: {detail}. List each in a "
            "Prerequisites/Requirements section in SKILL.md, the compatibility "
            "frontmatter field, or the skill's README.md so a reader knows what "
            "the skill needs installed."
        )

    # -- Size check (warn, not fail) ------------------------------------

    estimated_tokens = len(content) // 4
    line_count = len(lines)
    if line_count > 500 or estimated_tokens > 5000:
        warnings.append(
            f"SKILL.md is large ({line_count} lines, ~{estimated_tokens} tokens). "
            "Consider moving detail to references/ for progressive disclosure."
        )

    return errors, warnings


def list_tools(skill_dir: str, use_json: bool = False):
    """Print each detected external tool, where it is used, and whether it is declared."""
    skill_dir = os.path.expanduser(skill_dir)
    skill_file = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_file) or "SKILL.md" not in os.listdir(skill_dir):
        print(f"{RED}No SKILL.md in {skill_dir}{RESET}", file=sys.stderr)
        sys.exit(2)

    content, parsed = _read_frontmatter(skill_file)
    used, declared = detect_dependencies(skill_dir, content, parsed)

    if use_json:
        print(
            json.dumps(
                {
                    "skill_dir": skill_dir,
                    "tools": [
                        {
                            "tool": tool,
                            "declared": tool in declared,
                            "used_in": sorted(set(used[tool])),
                        }
                        for tool in sorted(used)
                    ],
                },
                indent=2,
            )
        )
        sys.exit(0)

    print(f"{BOLD}External tools detected in {skill_dir}{RESET}")
    if not used:
        print(f"  {GREEN}none{RESET}")
        sys.exit(0)

    for tool in sorted(used):
        mark = f"{GREEN}declared{RESET}" if tool in declared else f"{YELLOW}UNDECLARED{RESET}"
        where = ", ".join(sorted(set(used[tool])))
        print(f"  {BOLD}{tool}{RESET}: {mark} - used in {where}")
    sys.exit(0)


def main():
    if "--help" in sys.argv or "-h" in sys.argv:
        usage()

    use_json = "--json" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]

    if not args:
        print("Error: skill directory path is required.", file=sys.stderr)
        print(
            "Usage: uv run scripts/validate-skill.py <skill-directory>",
            file=sys.stderr,
        )
        sys.exit(2)

    skill_dir = args[0]

    if "--list-tools" in sys.argv:
        list_tools(skill_dir, use_json=use_json)

    errors, warnings = validate(skill_dir)
    has_errors = len(errors) > 0
    has_warnings = len(warnings) > 0

    if use_json:
        result = {
            "skill_dir": skill_dir,
            "valid": not has_errors,
            "errors": errors,
            "warnings": warnings,
        }
        print(json.dumps(result, indent=2))
    else:
        if has_errors:
            print(f"{BOLD}{RED}VALIDATION FAILED{RESET} - {skill_dir}")
            for e in errors:
                print(f"  {RED}FAIL:{RESET} {e}")
            for w in warnings:
                print(f"  {YELLOW}WARN:{RESET} {w}")
        elif has_warnings:
            print(f"{BOLD}{YELLOW}VALIDATION PASSED with warnings{RESET} - {skill_dir}")
            for w in warnings:
                print(f"  {YELLOW}WARN:{RESET} {w}")
        else:
            print(f"{BOLD}{GREEN}VALIDATION PASSED{RESET} - {skill_dir}")

    sys.exit(1 if has_errors else 0)


if __name__ == "__main__":
    main()
