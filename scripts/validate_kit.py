#!/usr/bin/env python3
"""Check the kit's structure and writing rules.

Run from the repository root (or pass --root):

    python scripts/validate_kit.py

Python 3.8+ standard library only. Works on Windows, macOS and Linux.
Exit code 0 when everything passes, 1 when there are problems (each one is listed).

Rules come from docs/SPEC.md sections 3, 4 and 6.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

NAME_RE = re.compile(r"^[a-z0-9-]+$")
NAME_MAX = 64
DESCRIPTION_MAX = 1024
SKILL_BODY_MAX_LINES = 500
CLAUDE_BLOCK_MAX_LINES = 70
FORBIDDEN_IN_NAME = ("claude", "anthropic")
DASHES = {"\u2014": "em dash", "\u2013": "en dash"}
DASH_CHECK_DIRS = ("skills", "agents", "templates")
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".rbxm", ".rbxl", ".webp"}

LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(.*)$")


class Report:
    def __init__(self, root):
        self.root = root
        self.problems = []

    def add(self, path, message):
        try:
            shown = Path(path).resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            shown = str(path)
        self.problems.append("{}: {}".format(shown, message))


def read_text(path):
    # utf-8-sig drops a leading byte order mark if an editor added one.
    return path.read_text(encoding="utf-8-sig")


def unquote_scalar(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        inner = value[1:-1]
        if value[0] == "'":
            return inner.replace("''", "'")
        return inner.replace('\\"', '"').replace("\\\\", "\\")
    return value


def parse_frontmatter(text):
    """Return (fields, body_lines, error). Handles the simple YAML used in frontmatter:
    key: value, quoted values, block scalars (| and >) and indented continuation lines."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, None, "frontmatter must start with '---' on line 1"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, None, "frontmatter has no closing '---'"
    fields = {}
    current = None
    style = None
    parts = []

    def finish():
        if current is None:
            return
        if style == "|":
            fields[current] = "\n".join(parts).strip()
        else:
            fields[current] = unquote_scalar(" ".join(p.strip() for p in parts if p.strip()))

    for raw in lines[1:end]:
        if not raw.strip():
            if current is not None and style == "|":
                parts.append("")
            continue
        if raw.startswith("#"):
            continue
        match = KEY_RE.match(raw)
        if match and not raw[0].isspace():
            finish()
            current = match.group(1)
            value = match.group(2).strip()
            if value[:1] in ("|", ">"):
                style = value[0]
                parts = []
            else:
                style = "plain"
                parts = [value] if value else []
        elif current is not None and raw[:1].isspace():
            parts.append(raw.strip())
        else:
            return None, None, "cannot read frontmatter line: {!r}".format(raw)
    finish()
    return fields, lines[end + 1:], None


def check_name(report, path, name, expected):
    if not name:
        report.add(path, "frontmatter is missing 'name'")
        return
    if name != expected:
        report.add(path, "name '{}' must equal '{}'".format(name, expected))
    if not NAME_RE.match(name):
        report.add(path, "name '{}' may only use lowercase letters, digits and hyphens".format(name))
    if len(name) > NAME_MAX:
        report.add(path, "name is {} characters; the limit is {}".format(len(name), NAME_MAX))
    for word in FORBIDDEN_IN_NAME:
        if word in name.lower():
            report.add(path, "name must not contain '{}'".format(word))


def relative_links(body_lines):
    in_fence = False
    for number, line in body_lines:
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for target in LINK_RE.findall(INLINE_CODE_RE.sub("", line)):
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith(("#", "/")):
                continue
            yield number, target


def check_skills(report, root):
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        report.add(skills_dir, "folder is missing")
        return
    folders = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if not folders:
        report.add(skills_dir, "contains no skill folders")
    for folder in folders:
        skill = folder / "SKILL.md"
        if not skill.is_file():
            report.add(folder, "has no SKILL.md")
            continue
        text = read_text(skill)
        fields, body, error = parse_frontmatter(text)
        if error:
            report.add(skill, error)
            continue
        check_name(report, skill, fields.get("name", ""), folder.name)
        description = fields.get("description", "")
        if not description:
            report.add(skill, "frontmatter is missing 'description'")
        elif len(description) > DESCRIPTION_MAX:
            report.add(skill, "description is {} characters; the limit is {}".format(
                len(description), DESCRIPTION_MAX))
        if len(body) > SKILL_BODY_MAX_LINES:
            report.add(skill, "body is {} lines; the limit is {}".format(
                len(body), SKILL_BODY_MAX_LINES))
        first_body_line = len(text.splitlines()) - len(body) + 1
        numbered = list(enumerate(body, start=first_body_line))
        for number, target in relative_links(numbered):
            file_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not file_part:
                continue
            if not (skill.parent / file_part).is_file():
                report.add(skill, "line {}: link target '{}' does not exist".format(number, target))


def check_agents(report, root):
    agents_dir = root / "agents"
    if not agents_dir.is_dir():
        report.add(agents_dir, "folder is missing")
        return
    for agent in sorted(agents_dir.glob("*.md")):
        fields, _, error = parse_frontmatter(read_text(agent))
        if error:
            report.add(agent, error)
            continue
        name = fields.get("name", "")
        if not name:
            report.add(agent, "frontmatter is missing 'name'")
        elif name != agent.stem:
            report.add(agent, "name '{}' must equal the file name '{}'".format(name, agent.stem))
        if not fields.get("description", ""):
            report.add(agent, "frontmatter is missing 'description'")


def load_json(report, path):
    if not path.is_file():
        report.add(path, "file is missing")
        return None
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        report.add(path, "is not valid JSON: {}".format(exc))
        return None


def check_manifests(report, root):
    plugin_path = root / ".claude-plugin" / "plugin.json"
    market_path = root / ".claude-plugin" / "marketplace.json"
    plugin = load_json(report, plugin_path)
    market = load_json(report, market_path)
    if isinstance(plugin, dict):
        if "version" in plugin:
            report.add(plugin_path, "must not have a 'version' field (SPEC section 3)")
        if not plugin.get("name"):
            report.add(plugin_path, "is missing 'name'")
    elif plugin is not None:
        report.add(plugin_path, "must be a JSON object")
    if isinstance(market, dict):
        entries = market.get("plugins")
        if not isinstance(entries, list) or not entries:
            report.add(market_path, "needs a non-empty 'plugins' list")
            entries = []
        for entry in entries:
            if isinstance(entry, dict) and "version" in entry:
                report.add(market_path, "plugin entry '{}' must not have a 'version' field".format(
                    entry.get("name", "?")))
        if isinstance(plugin, dict) and plugin.get("name"):
            names = [e.get("name") for e in entries if isinstance(e, dict)]
            if plugin["name"] not in names:
                report.add(market_path, "has no plugin entry named '{}' (the name in plugin.json); "
                                        "found: {}".format(plugin["name"], names or "none"))
    elif market is not None:
        report.add(market_path, "must be a JSON object")


def check_claude_block(report, root):
    block = root / "templates" / "CLAUDE.block.md"
    if not block.is_file():
        report.add(block, "file is missing")
        return
    count = len(read_text(block).splitlines())
    if count > CLAUDE_BLOCK_MAX_LINES:
        report.add(block, "is {} lines; the limit is {}".format(count, CLAUDE_BLOCK_MAX_LINES))


def check_dashes(report, root):
    for folder in DASH_CHECK_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            if path.suffix.lower() in BINARY_SUFFIXES:
                continue
            try:
                text = read_text(path)
            except UnicodeDecodeError:
                report.add(path, "is not valid UTF-8 text")
                continue
            for number, line in enumerate(text.splitlines(), start=1):
                for char, label in DASHES.items():
                    if char in line:
                        report.add(path, "line {}: contains an {} (use a comma, colon or "
                                         "hyphen instead)".format(number, label))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate the kit's structure and writing rules.")
    parser.add_argument("--root", default=None,
                        help="repository root (default: the folder above this script)")
    args = parser.parse_args(argv)
    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    report = Report(root)
    check_skills(report, root)
    check_agents(report, root)
    check_manifests(report, root)
    check_claude_block(report, root)
    check_dashes(report, root)

    if report.problems:
        print("validate_kit: {} problem(s) found:".format(len(report.problems)))
        for problem in report.problems:
            print("  " + problem)
        return 1
    print("validate_kit: all checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
