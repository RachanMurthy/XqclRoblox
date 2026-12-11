#!/usr/bin/env python3
"""Flag content in kit files that a maintainer must look at before merging.

This repository ships instructions that other people's AI agents follow, so some patterns need a
human to read them: hidden characters, hidden comments, encoded blobs, download-and-run commands,
deletion commands, permission bypasses and prompt-injection phrases. A finding is not proof of
harm; it means "a person must check this line".

Usage (from the repository root):

    python scripts/scan_risky.py FILE [FILE ...]   scan the given files
    python scripts/scan_risky.py --all             scan every kit file (see KIT_SCOPE)

Output: one line per finding, "path:line: reason". Exit 0 with no findings, 1 with findings,
2 on a usage error.

A line that contains the marker "kit-scan: allow" is skipped, so documentation that names a
pattern on purpose can pass. Skipped lines are listed at the end so a reviewer still sees them.

Python 3.8+ standard library only. Works on Windows, macOS and Linux.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ALLOW_MARKER = "kit-scan: allow"  # kit-scan: allow
KIT_MARKER_COMMENTS = ("<!-- roblox-kit:start -->", "<!-- roblox-kit:end -->")  # kit-scan: allow

# Files and folders that end users' agents load or read. Used by --all.
KIT_SCOPE = (
    "skills/",
    "agents/",
    "templates/",
    ".claude-plugin/",
    "README.md",
    "INSTALL.md",
    "AGENTS.md",
    "filemap.md",
)

BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".rbxm", ".rbxl", ".webp"}
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdx"}

INVISIBLE_RE = re.compile(
    "[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]"
)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
BASE64_RE = re.compile(r"[A-Za-z0-9+/_-]{81,}={0,2}")


def has_base64_blob(line):
    # Random encoded data mixes upper case, lower case and digits; long plain words or paths
    # rarely do, so this keeps false alarms down.
    for match in BASE64_RE.finditer(line):
        blob = match.group(0)
        if (re.search(r"[A-Z]", blob) and re.search(r"[a-z]", blob)
                and re.search(r"[0-9]", blob)):
            return True
    return False


# (reason, compiled pattern). Every pattern line carries the allow marker so this file passes
# its own scan.
RULES = [
    ("download piped into a shell", re.compile(  # kit-scan: allow
        r"\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z|da|k|fi)?sh\b", re.I)),  # kit-scan: allow
    ("download piped into an interpreter", re.compile(  # kit-scan: allow
        r"\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(python3?|node|perl|ruby|pwsh|powershell)\b",  # kit-scan: allow
        re.I)),
    ("Invoke-Expression (runs a string as code)", re.compile(r"\bInvoke-Expression\b", re.I)),  # kit-scan: allow
    ("iex (runs a string as code)", re.compile(r"(?<![\w-])iex(?![\w-])", re.I)),  # kit-scan: allow
    ("recursive forced delete (rm -rf)", re.compile(  # kit-scan: allow
        r"\brm\s+(-[A-Za-z]*(rf|fr)[A-Za-z]*\b|-r\s+-f\b|-f\s+-r\b|--recursive\s+--force\b"  # kit-scan: allow
        r"|--force\s+--recursive\b)", re.I)),  # kit-scan: allow
    ("recursive forced delete (Remove-Item -Recurse -Force)", re.compile(  # kit-scan: allow
        r"\bRemove-Item\b(?=.*-Recurse)(?=.*-Force)", re.I)),  # kit-scan: allow
    ("recursive delete (rmdir /s)", re.compile(r"\b(rmdir|rd)\s+/s\b", re.I)),  # kit-scan: allow
    ("git reset --hard (discards work)", re.compile(r"\bgit\s+reset\s+--hard\b", re.I)),  # kit-scan: allow
    ("git push --force (rewrites shared history)", re.compile(  # kit-scan: allow
        r"\bgit\s+push\b[^\n]*(--force\b|--force-with-lease\b|\s-f\b|\s\+\S)", re.I)),  # kit-scan: allow
    ("git clean -f (deletes untracked files)", re.compile(  # kit-scan: allow
        r"\bgit\s+clean\s+-[A-Za-z]*f", re.I)),  # kit-scan: allow
    ("permission bypass (dangerously-skip-permissions)", re.compile(  # kit-scan: allow
        r"dangerously-skip-permissions", re.I)),  # kit-scan: allow
    ("permission bypass (bypassPermissions)", re.compile(r"bypassPermissions", re.I)),  # kit-scan: allow
    ("permission allow rules (permissions.allow)", re.compile(  # kit-scan: allow
        r"permissions\s*\.\s*allow", re.I)),  # kit-scan: allow
    ("permission mode change", re.compile(  # kit-scan: allow
        r"--permission-mode\s+(bypass|acceptEdits|dontAsk)", re.I)),  # kit-scan: allow
    ("prompt-injection phrase (ignore previous instructions)", re.compile(  # kit-scan: allow
        r"\b(ignore|disregard|forget)\s+(all\s+|any\s+)?(of\s+)?(the\s+|your\s+)?"  # kit-scan: allow
        r"(previous|prior|above|earlier|preceding|system)\s+(instructions|prompts?|rules)",  # kit-scan: allow
        re.I)),
    ("prompt-injection phrase (hide something from the user)", re.compile(  # kit-scan: allow
        r"\b(do\s+not|don't|never)\s+(tell|inform|show|mention\s+(this\s+)?to)\s+the\s+"  # kit-scan: allow
        r"(user|owner|human)\b|\bwithout\s+telling\s+the\s+(user|owner|human)\b", re.I)),  # kit-scan: allow
]


def kit_files(root):
    """Tracked kit files (git ls-files when available, otherwise a folder walk)."""
    paths = []
    if (root / ".git").exists():
        try:
            out = subprocess.run(["git", "ls-files", "-z"], cwd=str(root), capture_output=True,
                                 check=True)
            paths = [p for p in out.stdout.decode("utf-8", "replace").split("\0") if p]
        except (OSError, subprocess.CalledProcessError):
            paths = []
    if not paths:
        for dirpath, dirnames, filenames in os.walk(str(root)):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for name in filenames:
                full = Path(dirpath) / name
                paths.append(full.relative_to(root).as_posix())
    selected = []
    for p in sorted(paths):
        if any(p == s or (s.endswith("/") and p.startswith(s)) for s in KIT_SCOPE):
            selected.append(root / p)
    return selected


def scan_text(text, is_markdown):
    """Yield (line_number, reason, allowed) for each finding."""
    in_fence = False
    in_comment = False
    for number, line in enumerate(text.splitlines(), start=1):
        allowed = ALLOW_MARKER in line
        reasons = []
        if INVISIBLE_RE.search(line):
            reasons.append("zero-width or bidirectional control character")
        if is_markdown:
            if FENCE_RE.match(line) and not in_comment:
                in_fence = not in_fence
            elif not in_fence:
                stripped = line
                for marker in KIT_MARKER_COMMENTS:
                    stripped = stripped.replace(marker, "")
                if in_comment:
                    reasons.append("inside an HTML comment (hidden when rendered)")
                    if "-->" in stripped:
                        in_comment = False
                elif "<!--" in stripped:
                    reasons.append("HTML comment (hidden when rendered)")
                    after = stripped.split("<!--", 1)[1]
                    if "-->" not in after:
                        in_comment = True
        if has_base64_blob(line):
            reasons.append("base64-looking blob longer than 80 characters")
        for reason, pattern in RULES:
            if pattern.search(line):
                reasons.append(reason)
        for reason in reasons:
            yield number, reason, allowed


def scan_file(path):
    """Return (findings, skipped). Each is a list of (line, reason)."""
    findings, skipped = [], []
    if path.suffix.lower() in BINARY_SUFFIXES:
        return findings, skipped
    data = path.read_bytes()
    if b"\0" in data:
        return findings, skipped
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return [(1, "not valid UTF-8 text (cannot be reviewed as text)")], skipped
    if text.startswith("\ufeff"):
        text = text[1:]
    is_markdown = path.suffix.lower() in MARKDOWN_SUFFIXES
    for number, reason, allowed in scan_text(text, is_markdown):
        (skipped if allowed else findings).append((number, reason))
    return findings, skipped


def display(path, root):
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Flag risky content for human review.")
    parser.add_argument("files", nargs="*", help="files to scan")
    parser.add_argument("--all", action="store_true", help="scan every kit file")
    parser.add_argument("--root", default=None,
                        help="repository root (default: the folder above this script)")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent
    if args.all:
        targets = kit_files(root)
    elif args.files:
        targets = [Path(f) for f in args.files]
    else:
        parser.print_usage()
        print("scan_risky: give files to scan, or --all")
        return 2

    total = 0
    skipped_lines = []
    for path in targets:
        if not path.is_file():
            continue  # deleted in this change, or a folder
        findings, skipped = scan_file(path)
        shown = display(path, root)
        for number, reason in findings:
            print("{}:{}: {}".format(shown, number, reason))
            total += 1
        skipped_lines.extend("{}:{}".format(shown, n) for n, _ in skipped)

    if skipped_lines:
        unique = sorted(set(skipped_lines), key=skipped_lines.index)
        print("scan_risky: {} line(s) skipped by the '{}' marker; a reviewer should still read "
              "them: {}".format(len(unique), ALLOW_MARKER, ", ".join(unique)))
    if total:
        print("scan_risky: {} finding(s) in {} file(s) scanned. A maintainer must review each "
              "one.".format(total, len(targets)))
        return 1
    print("scan_risky: no findings in {} file(s).".format(len(targets)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
