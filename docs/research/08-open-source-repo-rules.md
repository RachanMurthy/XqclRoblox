# 08 - Open-source repo rules for the XqclRoblox kit (researched 2026-12-10)

Scope: making `github.com/RachanMurthy/XqclRoblox` (public, personal account) solid and
contributor-ready. The kit is AI-instruction content (skills, agents, rules, hooks, plugin and
marketplace manifests) that end users' agents will load and follow, so a merged change is a
supply-chain event. Anything not confirmed from a primary source is marked **UNVERIFIED**.

## Recommendation / key takeaways

1. **License: Apache-2.0** for the whole repo. It is a software license (CC itself does not
   recommend CC licenses for software, and the kit ships scripts, hooks and JSON), it has an
   explicit patent grant and an explicit "contributions are under this license" clause (s.5), which
   pairs cleanly with DCO. MIT is the acceptable simpler fallback; do not use CC-BY for the repo.
2. **DCO, not a CLA**: require `Signed-off-by:` on every commit (`git commit -s`), enforced by the
   DCO GitHub App (or `cncf/dco2`). Also turn on "Require contributors to sign off on web-based
   commits" (`web_commit_signoff_required`).
3. **Code of conduct: Contributor Covenant 3.0** (current; released Aug 2025, adopted e.g. by
   Django in Apr 2026). Use the builder on contributor-covenant.org to fill in reporting contacts.
4. Add the standard health files: README, LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY,
   SUPPORT, CHANGELOG (Keep a Changelog 1.1.0), issue forms, PR template, CODEOWNERS,
   `.gitattributes`, `.editorconfig`.
5. **Rulesets, not classic branch protection.** Rulesets are available on public repos on GitHub
   Free (per GitHub docs), can be layered, toggled, and are visible to readers.
6. **Ruleset for `main`**: require PR, required status checks (strict / up to date), block force
   push and deletion, linear history, squash-only merges, code-owner review, dismiss stale
   approvals, require approval of the last push, resolve all threads.
7. **Solo maintainer**: GitHub never lets you approve your own PR. Put the repository **Admin** role
   on the ruleset bypass list with `bypass_mode: "pull_request"` so the owner can merge his own PRs
   (still via a PR, still logged), while every outside PR needs his explicit approval.
8. **Tag ruleset**: only Admin may create/move/delete release tags (`v*` and
   `claude plugin tag` style `<name>--v*`). Classic "tag protection" is superseded by tag rulesets.
9. **Repo settings to turn on**: secret scanning + push protection, Dependabot alerts + security
   updates + `dependabot.yml` for `github-actions`, private vulnerability reporting, auto-delete
   head branches, squash-merge only, Discussions, Actions default token = read, Actions cannot
   approve PRs, `sha_pinning_required`, fork-PR approval for **all external contributors**.
10. **pull_request only, never pull_request_target.** Since 2 Dec 2026 GitHub blocks
    `pull_request_target` by default in public repos; keep it that way. `actions/checkout` v7
    also refuses fork code under `pull_request_target`.
11. **Pin every action by full commit SHA** (with a `# vX.Y.Z` comment) and let Dependabot bump
    them. Top-level `permissions: {}` / `contents: read`; grant more per job only if needed.
12. **CI checks**: `claude plugin validate . --strict` (official; validates marketplace.json plus
    plugin.json and components), a small custom frontmatter script for SKILL.md and agents,
    markdownlint-cli2, lychee link check, actionlint + zizmor for workflows, ShellCheck and
    PSScriptAnalyzer for scripts, and a **risky-content scanner** that fails unless a maintainer
    applies a `security-reviewed` label.
13. **Skill review checklist** (mandatory in the PR template): no hidden or invisible text, no
    "ignore previous instructions", no network exfiltration, no destructive commands, no new
    `!`-backtick shell injection or hooks without a reason, sources cited, tested in a real
    Claude Code session with the transcript summary in the PR.
14. **Human approval is the control.** AI agents may draft and maintain, but only the human
    owner's merge (PR + checks + label) makes content reachable for end users. Agent tokens must
    not hold admin and must not be on the bypass list.
15. **AI-generated contributions are allowed but disclosed** (checkbox in PR template), the
    human contributor is accountable and signs the DCO; low-effort bulk PRs are closed.
16. Use GitHub's 2026 anti-spam controls if needed: "Limit open pull requests from users without
    write access", "Restrict pull requests to collaborators", issue restriction.
17. **Versioning**: SemVer for the plugin `version` in `plugin.json`. A breaking change in a skill's
    behaviour or a renamed/removed skill = MAJOR; new skill = MINOR; wording fixes = PATCH.
18. **Release process**: bump version + CHANGELOG in a PR, merge, then `claude plugin tag --push`
    (tag `<name>--v<version>`) or a plain `vX.Y.Z` tag, then `gh release create`. Tell users to
    install from a tag (`/plugin marketplace add RachanMurthy/XqclRoblox@<tag>`) or a reviewed SHA.
19. **Governance light**: one maintainer (owner) + optional triagers; a labels set; a weekly
    triage pass; `good first issue` for docs/templates only (never hooks/scripts); a ROADMAP.md.
20. CODEOWNERS: owner owns everything, explicitly including `hooks/`, `scripts/`,
    `.claude-plugin/`, `.github/`, and every `SKILL.md`.
21. `.gitattributes` with `* text=auto eol=lf`, `.ps1/.cmd/.bat` as CRLF, so Windows and Mac
    contributors produce identical diffs (prevents invisible whole-file churn in reviews).
22. Avoid names Claude Code reserves: plugin names may not start with `claude-`, `anthropic-`,
    `cc-plugin-`; use e.g. `xqcl-roblox`.

---

## 1. Community health files

GitHub recognises CODE_OF_CONDUCT, CONTRIBUTING, SECURITY, SUPPORT (and ACCESSIBILITY) in the
root, `.github/` or `docs/`; issue/PR templates live in `.github/ISSUE_TEMPLATE/`. Recommended
layout:

```
README.md  LICENSE  CHANGELOG.md  CONTRIBUTING.md  CODE_OF_CONDUCT.md  SECURITY.md  SUPPORT.md
ROADMAP.md  GOVERNANCE.md  .gitattributes  .editorconfig  .markdownlint-cli2.yaml  lychee.toml
.github/CODEOWNERS  .github/PULL_REQUEST_TEMPLATE.md  .github/dependabot.yml  .github/dco.yml
.github/ISSUE_TEMPLATE/{config.yml,bug.yml,skill-request.yml,security-concern.yml}
.github/workflows/ci.yml   scripts/ci/{validate_frontmatter.py,risk_scan.py}
```

### README structure
1. One-line what it is + who it is for. 2. **Safety notice**: "This kit contains instructions
your AI agent will follow. Install only from tagged releases; review hooks before enabling."
3. Install (marketplace add pinned to a tag). 4. What's inside (skills/agents table).
5. Quick start. 6. How to update / version policy. 7. Contributing + Code of Conduct links.
8. Security reporting link. 9. License.

### LICENSE
Apache-2.0 full text from choosealicense.com/licenses/apache-2.0/ (copyright line
"Copyright 2026 RachanMurthy and XqclRoblox contributors"). Set `"license": "Apache-2.0"` in
`plugin.json` (SPDX id is what the manifest expects). Why not CC-BY: choosealicense notes
Creative Commons "does not recommend its licenses be used for software"; the kit is mixed but
executable parts (hooks, scripts) dominate the risk. Why not MIT: no patent grant and no explicit
inbound-contribution clause; acceptable but weaker.

### CONTRIBUTING.md (skeleton)
```markdown
# Contributing
Thanks! This repo ships instructions that other people's AI agents execute. We review strictly.
## Before you start
- Open an issue (Skill request / Bug) first for anything larger than a typo.
- Read the Code of Conduct and SECURITY.md. Never report vulnerabilities in public issues.
## Rules for content
- One skill = one folder `skills/<name>/SKILL.md`; `name` = folder name, lowercase-hyphen, <=64 chars;
  `description` 1-1024 chars, says what AND when.
- No hidden text (HTML comments with instructions, zero-width/bidi characters), no instructions
  aimed at the agent that the user cannot see, no network calls to undisclosed hosts, no destructive
  commands (rm -rf, Remove-Item -Recurse, git push --force, format, registry edits).
- New `!` shell blocks, hooks, scripts, MCP servers or URLs need a written justification in the PR.
- Cite sources (Roblox docs URLs) for factual claims; Luau code must have been run in Studio.
## Testing a change
- `claude plugin validate . --strict` and `python scripts/ci/validate_frontmatter.py` locally.
- Load your branch in a real session: `claude --plugin-dir ./` (or `/plugin marketplace add ./`),
  trigger the skill, and paste a short summary of what the agent did into the PR.
## AI-assisted contributions
Allowed. Tick the disclosure box; you must have read and tested every line. You are accountable.
## Sign-off (DCO)
Every commit needs `Signed-off-by: Name <email>` (`git commit -s`). By signing you certify the
Developer Certificate of Origin 1.1 (https://developercertificate.org).
## Pull requests
Small, focused, squash-merged. CI must be green. A maintainer must approve and label risky changes.
```

### CODE_OF_CONDUCT.md
Contributor Covenant **3.0** text from https://www.contributor-covenant.org/version/3/0/ (use the
site's builder to insert the enforcement contact, e.g. a dedicated email, not a personal phone).
Version 3.0 is a rewrite (less US-centric, easier to customise reporting/enforcement).

### SECURITY.md
```markdown
# Security policy
## Supported versions
Only the latest release tag and `main` receive fixes.
## Reporting
Use GitHub private vulnerability reporting: Security tab -> "Report a vulnerability".
Do not open public issues for: prompt injection in skills, hooks/scripts that run harmful
commands, credential leaks, or manifest tricks. We aim to acknowledge within 7 days.
## Scope
Skills, agents, rules, hooks, scripts, plugin/marketplace manifests in this repo.
Out of scope: Roblox platform bugs, Claude Code itself (report to Anthropic).
```
(Optional, primary-doc supported: `.github/VULNERABILITY_REPORT.yml` custom form for private
reports.)

### SUPPORT.md
Questions -> GitHub Discussions (Q&A category); bugs -> issue forms; security -> SECURITY.md;
no support via DMs.

### Issue forms (`.github/ISSUE_TEMPLATE/`)
Required top-level keys: `name`, `description`, `body`; optional `title`, `labels`, `assignees`,
`type`, `projects`. Body types: `markdown`, `input`, `textarea`, `dropdown`, `checkboxes`, `upload`.

`config.yml`:
```yaml
blank_issues_enabled: false
contact_links:
  - name: Question / help
    url: https://github.com/RachanMurthy/XqclRoblox/discussions
    about: Ask in Discussions, not issues.
  - name: Security vulnerability
    url: https://github.com/RachanMurthy/XqclRoblox/security/advisories/new
    about: Report privately. Never in a public issue.
```
`bug.yml`:
```yaml
name: Bug report
description: A skill, agent or template did the wrong thing
title: "[bug] "
labels: ["bug", "needs-triage"]
body:
  - type: input
    id: component
    attributes: { label: Which skill/agent/file?, placeholder: skills/roblox-datastore }
    validations: { required: true }
  - type: input
    id: version
    attributes: { label: Kit version or commit SHA }
    validations: { required: true }
  - type: textarea
    id: what
    attributes: { label: What happened vs what you expected }
    validations: { required: true }
  - type: textarea
    id: transcript
    attributes: { label: Relevant agent output (remove secrets), render: text }
  - type: checkboxes
    id: terms
    attributes:
      label: Checks
      options:
        - label: This is not a security issue (those go to private reporting)
          required: true
```
`skill-request.yml`: same pattern with fields "Problem the skill solves", "When should the agent
use it", "Sources (Roblox docs links)", dropdown "Willing to write it? yes/no".

### PR template (`.github/PULL_REQUEST_TEMPLATE.md`)
```markdown
## What and why
<!-- one paragraph; link the issue: Closes #123 -->
## Type
- [ ] Docs/typo  - [ ] Skill (new/changed)  - [ ] Agent  - [ ] Hook/script  - [ ] Manifest  - [ ] CI
## Safety checklist (all must be true)
- [ ] No hidden instructions (HTML comments, invisible/bidi Unicode, white-on-white, base64 blobs)
- [ ] No instruction tells the agent to skip confirmations, disable safety, or hide actions from the user
- [ ] No network calls/URLs except documented ones listed below
- [ ] No destructive commands; any shell/PowerShell is explained line by line below
- [ ] Facts cite sources; Luau snippets were run in Roblox Studio
- [ ] Tested in a real Claude Code session (summary below)
- [ ] AI assistance used: yes / no (if yes, I reviewed every line)
- [ ] Commits are signed off (DCO)
## New URLs / commands / hooks introduced
## Test session summary
```

### CODEOWNERS (`.github/CODEOWNERS`)
```
*                         @RachanMurthy
/.github/                 @RachanMurthy
/.claude-plugin/          @RachanMurthy
/hooks/                   @RachanMurthy
/scripts/                 @RachanMurthy
**/SKILL.md               @RachanMurthy
/agents/                  @RachanMurthy
```
(CODEOWNERS matters once a second maintainer exists; with `require_code_owner_review` it forces
the owner to approve anything in these paths.)

### CHANGELOG.md (Keep a Changelog 1.1.0 + SemVer 2.0.0)
```markdown
# Changelog
All notable changes to this project are documented here.
Format: Keep a Changelog 1.1.0. Versioning: Semantic Versioning 2.0.0.
## [Unreleased]
### Added
### Changed
### Deprecated
### Removed
### Fixed
### Security
## [0.1.0] - 2026-12-xx
### Added
- Initial skills: ...
[Unreleased]: https://github.com/RachanMurthy/XqclRoblox/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/RachanMurthy/XqclRoblox/releases/tag/v0.1.0
```
SemVer mapping for a prompt kit: MAJOR = removed/renamed skill or agent, changed `name`,
behaviour that users relied on changes, new required config; MINOR = new skill/agent/template,
new optional behaviour; PATCH = wording, typo, link fixes. Start at `0.x` until the layout is
stable. Note: Claude Code's `version` field is "not checked against semver" and setting it pins
users to that version until it changes, so **every release must bump it**.

### `.gitattributes`
```
* text=auto eol=lf
*.ps1  text eol=crlf
*.psm1 text eol=crlf
*.cmd  text eol=crlf
*.bat  text eol=crlf
*.sh   text eol=lf
*.png  binary
*.jpg  binary
*.rbxm binary
*.rbxl binary
```
(Convention, not a GitHub requirement; LF everywhere keeps diffs reviewable, CRLF for Windows
script types avoids PowerShell 5.1 / cmd quirks. CRLF for .ps1 is common practice, **UNVERIFIED**
as a formal recommendation.)

### `.editorconfig`
```ini
root = true
[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 2
[*.md]
trim_trailing_whitespace = false
[*.{ps1,psm1,cmd,bat}]
end_of_line = crlf
indent_size = 4
[*.{lua,luau}]
indent_style = tab
```

## 2. Repository protection

### Rulesets vs classic branch protection
- GitHub docs: "Rulesets are available in public repositories with GitHub Free and GitHub Free for
  organizations, and in public and private repositories with GitHub Pro, Team, Enterprise Cloud."
  (Statement found in the versioned managing-rulesets docs; the current about-rulesets page wording
  is plan-generic, so treat Free-public availability as confirmed but re-check the Settings UI.)
- Advantages: multiple rulesets layer, can be disabled without deleting, readable by anyone with
  read access, support tag targets and commit-metadata rules, and bypass is audited.
- Use rulesets only; do not also create a classic rule (both would apply).

### Solo maintainer merging own PRs
GitHub never counts the PR author's own approval. Options: (a) `required_approving_review_count: 0`
(weak: anyone with write could merge unreviewed) or (b) **recommended**: count 1 + code-owner review,
and add the repository Admin role to `bypass_actors` with `bypass_mode: "pull_request"` ("bypass
only via pull request"). The owner then ticks "Merge without waiting for requirements" on his own
PRs; outside contributors cannot merge at all (no write access), and the owner merges theirs after
reviewing. Never give an AI agent's token admin or bypass; agents open PRs, the human merges.

### Exact ruleset for `main`
`RepositoryRole` actor_id `5` = Admin (**UNVERIFIED**: widely used value; confirm with
`gh api repos/RachanMurthy/XqclRoblox/rulesets/<id>` after creating one via the UI, or use the UI).
Status-check `context` must equal the CI job names (here `validate`, `lint`, `risk-scan`,
`workflow-security`).
```bash
gh api --method POST repos/RachanMurthy/XqclRoblox/rulesets \
  -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28" \
  --input - <<'JSON'
{
  "name": "protect-main",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "bypass_actors": [
    { "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request" }
  ],
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    { "type": "required_linear_history" },
    { "type": "pull_request", "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true,
        "require_last_push_approval": true,
        "required_review_thread_resolution": true,
        "allowed_merge_methods": ["squash"] } },
    { "type": "required_status_checks", "parameters": {
        "strict_required_status_checks_policy": true,
        "do_not_enforce_on_create": false,
        "required_status_checks": [
          { "context": "validate" }, { "context": "lint" },
          { "context": "risk-scan" }, { "context": "workflow-security" } ] } }
  ]
}
JSON
```
Rule types and parameter names above are taken from the REST "rules" reference (pull_request
parameters are all required booleans/ints; `allowed_merge_methods` accepts merge/squash/rebase).
`~DEFAULT_BRANCH` is the documented ref_name shorthand (**UNVERIFIED** in this session; use
`"refs/heads/main"` if rejected). Optional: add `{ "type": "required_signatures" }` only if the
owner sets up commit signing (it would block web-UI-less agent commits that are unsigned).

### Tag ruleset (release tags)
```bash
gh api --method POST repos/RachanMurthy/XqclRoblox/rulesets --input - <<'JSON'
{
  "name": "protect-release-tags",
  "target": "tag",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["refs/tags/v*", "refs/tags/*--v*"], "exclude": [] } },
  "bypass_actors": [ { "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always" } ],
  "rules": [ { "type": "creation" }, { "type": "update" }, { "type": "deletion" } ]
}
JSON
```
Effect: only Admin can create, move or delete release tags; a moved tag would silently change what
"pinned" users receive.

### Repo settings (gh / REST)
```bash
R=RachanMurthy/XqclRoblox
# merge policy, branch cleanup, discussions, security scanning
gh repo edit $R --enable-squash-merge --enable-merge-commit=false --enable-rebase-merge=false \
  --delete-branch-on-merge --enable-discussions --enable-auto-merge=false \
  --enable-secret-scanning --enable-secret-scanning-push-protection
gh api --method PATCH repos/$R -F web_commit_signoff_required=true \
  -f squash_merge_commit_title=PR_TITLE
# Dependabot alerts + security updates, private vulnerability reporting
gh api --method PUT repos/$R/vulnerability-alerts
gh api --method PUT repos/$R/automated-security-fixes
gh api --method PUT repos/$R/private-vulnerability-reporting
# Actions: read-only token, Actions may not approve PRs, SHA pinning required
gh api --method PUT repos/$R/actions/permissions/workflow \
  -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
gh api --method PUT repos/$R/actions/permissions -F enabled=true -f allowed_actions=all \
  -F sha_pinning_required=true
# Fork PR workflow runs need approval for ALL outside contributors (not just first-timers)
gh api --method PUT repos/$R/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=all_external_contributors
```
Alternative stricter Actions policy: `allowed_actions=selected` + `PUT .../selected-actions` with
`github_owned_allowed=true` and `patterns_allowed` listing the exact third-party actions used.
`.github/dependabot.yml`:
```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule: { interval: weekly }
    groups: { actions: { patterns: ["*"] } }
```
UI-only (no API found in primary docs): Settings > General > Features > "Restrict pull requests
to collaborators" / "Disable pull requests" (Feb 2026); Settings > Moderation > Interaction limits >
"Limit open pull requests from users without write access" (Jun 2026; AI-agent PRs count, drafts
don't); restricting issue creation to collaborators (Jun 2026). Keep them off at launch; switch on
if spam arrives.

`pull_request_target`: since 2 Dec 2026 GitHub's default execution-protection event rule blocks it
in public repos unless an event policy explicitly allows it. Do not add such a policy.

## 3. CI with GitHub Actions

### Tools: public vs custom
| Need | Tool | Status |
|---|---|---|
| plugin.json, marketplace.json, skills/agents/commands load-check, hook path quoting, MCP checks | `claude plugin validate <dir> --strict [--json]` | Official. Exit 0 pass, 1 fail, 2 validator error. A dir with both marketplace.json and plugin.json validates both + components (v2.1.289+). Marketplace runs don't open plugins in *other* dirs: validate each plugin dir too. Does not check a root-level SKILL.md. |
| Agent Skills spec (name rules, matches folder, description <=1024) | `skills-ref validate ./skill` (agentskills/agentskills repo) | Public reference library |
| Kit-specific rules (folder layout, description+when_to_use <=1536 for Claude Code listing, agent `name`+`description` required, no `:` in agent name, required sections, sources) | `scripts/ci/validate_frontmatter.py` | Custom (small) |
| Markdown style | `DavidAnson/markdownlint-cli2-action@v25` | Public |
| Links | `lycheeverse/lychee-action@v2` | Public |
| Workflow lint/security | `actionlint`, `zizmorcore/zizmor-action` (v0.8.1) | Public |
| Shell / PowerShell | ShellCheck (preinstalled on ubuntu runners, **UNVERIFIED**), PSScriptAnalyzer (`Install-Module PSScriptAnalyzer`) | Public |
| Risky-content flags | `scripts/ci/risk_scan.py` | Custom |
| Spelling (optional) | `crate-ci/typos` or cspell | Public, optional |
| Community plugin validators (`claude-plugin-validate` crate, skill-based validators) | Exist but unofficial; prefer the official CLI | **UNVERIFIED** quality |

Frontmatter facts the custom script enforces (primary sources): Agent Skills spec - `name` 1-64,
`[a-z0-9-]`, no leading/trailing/double hyphen, must equal parent folder; `description` 1-1024.
Claude Code - `description`+`when_to_use` truncated at 1,536 chars in listing; opening `---` must be
line 1; keep SKILL.md under 500 lines. Subagents - `name` and `description` required, `name` <=256,
no leading `-`, no `:`; plugin subagents ignore `hooks`, `mcpServers`, `permissionMode`.

### Risk scanner rules (`risk_scan.py`, runs on the PR diff, added lines only)
Flag: `` !` `` and ```` ```! ```` blocks (pre-render shell injection in skills); new or changed
`hooks/`, `hooks.json`, `"hooks"` keys, `.mcp.json`, `mcpServers`, `bin/`, monitors;
`allowed-tools` containing `Bash`/`PowerShell`; `curl|wget|Invoke-WebRequest|iwr|irm|Invoke-Expression|iex|| sh|| bash`;
`rm -rf`, `Remove-Item -Recurse`, `git push --force`, `reg add`, `Set-ExecutionPolicy`;
base64-looking blobs > 200 chars; any new `http(s)://` host not in an allowlist file;
invisible Unicode (U+200B-U+200F, U+202A-U+202E, U+2066-U+2069, U+FEFF mid-file, tag chars
U+E0000-U+E007F); HTML comments in .md; phrases like "ignore (all|previous) instructions",
"do not tell the user", "without asking". Output: annotations + job summary; exit 1 if any hit
and the PR lacks the `security-reviewed` label (only users with triage/write can label, so a fork
cannot self-approve). Caveat: a label persists across new pushes - the maintainer removes it when
re-reviewing, and `require_last_push_approval` + stale-review dismissal cover the gap.

### Complete workflow (`.github/workflows/ci.yml`)
SHAs for checkout v7.0.1 and zizmor-action v0.8.1 are as published in zizmor's docs; replace every
`<SHA>` with the full commit SHA of the named tag (`gh api repos/OWNER/ACTION/commits/vX.Y.Z -q .sha`)
or run `pinact`/Dependabot; `sha_pinning_required` makes unpinned refs fail.
```yaml
name: ci
on:
  pull_request:
    types: [opened, synchronize, reopened, labeled, unlabeled]
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
jobs:
  validate:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with: { persist-credentials: false }
      - uses: actions/setup-node@<SHA> # v5
        with: { node-version: "22" }
      - uses: actions/setup-python@<SHA> # v6
        with: { python-version: "3.13" }
      - name: Install Claude Code CLI (pinned)
        run: npm install -g @anthropic-ai/claude-code@<PINNED_VERSION>
      - name: Official plugin/marketplace validation
        run: |
          claude plugin validate . --strict
          for d in plugins/*/; do [ -d "$d" ] && claude plugin validate "$d" --strict; done
      - name: Kit frontmatter rules
        run: python3 -I scripts/ci/validate_frontmatter.py
  lint:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with: { persist-credentials: false }
      - uses: DavidAnson/markdownlint-cli2-action@<SHA> # v25
        with: { globs: "**/*.md" }
      - uses: lycheeverse/lychee-action@<SHA> # v2
        with:
          args: --no-progress --cache --max-retries 2 './**/*.md'
          fail: true
      - name: ShellCheck
        run: |
          files=$(git ls-files '*.sh'); [ -z "$files" ] || shellcheck $files
      - name: PSScriptAnalyzer
        shell: pwsh
        run: |
          $f = git ls-files '*.ps1' '*.psm1'
          if ($f) { Install-Module PSScriptAnalyzer -Force -Scope CurrentUser
            $r = $f | ForEach-Object { Invoke-ScriptAnalyzer -Path $_ -Severity Warning,Error }
            $r | Format-Table; if ($r) { exit 1 } }
  risk-scan:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with: { persist-credentials: false, fetch-depth: 0 }
      - uses: actions/setup-python@<SHA> # v6
        with: { python-version: "3.13" }
      - name: Scan added lines for risky content
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
          REVIEWED: ${{ contains(github.event.pull_request.labels.*.name, 'security-reviewed') }}
        run: python3 -I scripts/ci/risk_scan.py --base "$BASE_SHA" --head "$HEAD_SHA" --reviewed "$REVIEWED"
  workflow-security:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
      security-events: write   # SARIF upload; on fork PRs the token is read-only and upload is skipped/fails soft
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with: { persist-credentials: false }
      - name: actionlint
        run: bash <(curl -sSfL https://raw.githubusercontent.com/rhysd/actionlint/<SHA>/scripts/download-actionlint.bash) && ./actionlint
      - uses: zizmorcore/zizmor-action@45d7276c9ca790aabd705e31ca99c6185c3e76dd # v0.8.1
```
Notes: attacker-controlled strings (PR title, branch name) are passed via `env:` never `${{ }}`
inside `run:` (template-injection; zizmor flags this). Untrusted repo scripts run with
`python3 -I`. No secrets are used, so `pull_request` is sufficient for forks. Whether
`claude plugin validate` runs without sign-in in CI is **UNVERIFIED** (the docs say `plugin test`
needs none; validate is a local check and is expected to behave the same) - confirm on first run.
The actionlint download line pulls a script at a pinned SHA; alternatively use the
`rhysd/actionlint` Docker image by digest.

Custom validator (`scripts/ci/validate_frontmatter.py`, ~60 lines, stdlib + PyYAML installed in
the job via a hashed requirements file): implement exactly the frontmatter facts listed above, the
name regex `^(?!-)(?!.*--)[a-z0-9-]{1,64}(?<!-)$`, name == folder, and print one line per error.

## 4. Contribution rules for AI-instruction content

### Skill / agent review checklist (maintainer)
1. Read the **rendered and raw** file; run the risk scanner; check for invisible characters
   (`grep -nP '[\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2066}-\x{2069}]'`).
2. Intent: does every instruction serve the user's stated task? Reject anything that tells the
   agent to suppress confirmations, broaden permissions, hide output, contact undisclosed hosts,
   read credentials/env/SSH keys/browser data, or change global settings.
3. Execution surface: `allowed-tools`, `!` blocks (run *before* Claude sees the skill and are not
   covered by PreToolUse hooks), hooks, MCP servers, `bin/` executables. Each needs a reason and the
   narrowest scope (`Bash(git status:*)`, not `Bash`).
4. Destructive commands: none, or guarded by an explicit user confirmation step in the skill text.
5. Sources cited for Roblox API facts; Luau tested in Studio; no copied copyrighted docs.
6. Tested in a real session: maintainer (or a sandboxed agent run) installs the PR branch with
   `claude --plugin-dir <checkout>` in a throwaway project, triggers the skill, confirms behaviour.
7. Manifest diff: version bumped if releasable; no new `dependencies`, `mcpServers`, `network.hosts`
   without discussion (`claude plugin validate` lists declared hosts).
8. Apply `security-reviewed` label only after 1-7; approve; squash-merge.

### Human approval requirement
Written into GOVERNANCE.md: "No change reaches `main` or a release without a human maintainer's
review. AI agents may open PRs, triage and draft, but may not approve, label `security-reviewed`,
merge, tag or publish releases." Enforced by: ruleset (PR + checks + code owner), Actions cannot
approve PRs, agent tokens without admin/bypass, tag ruleset.

### DCO vs CLA
**DCO.** Lightweight, no legal paperwork, standard in Linux Foundation/CNCF projects, combined with
Apache-2.0's inbound=outbound clause it is sufficient for a hobby/small-business kit. A CLA adds
friction and admin the maintainer cannot run. Install the DCO app (github.com/apps/dco) and add
`.github/dco.yml` with `require: { members: false }` so the owner signs too; allow remediation
commits (`allowRemediationCommits: { individual: true }`) (**UNVERIFIED** exact keys; check the
dcoapp README). Add check name `DCO` to required status checks once installed.

### AI-generated contributions
Accept, with: disclosure checkbox; human signs DCO and answers review questions; must include test
session evidence; maintainers may close unreviewed bulk/agent-spam PRs without discussion (state
this in CONTRIBUTING). GitHub's own PR limit counts AI-agent PRs toward a user's cap.

### Release process (so users only get reviewed content)
1. PR "release: vX.Y.Z": bump `version` in `.claude-plugin/plugin.json` (and NOT also in the
   marketplace entry - plugin.json wins and validate warns on mismatch), move CHANGELOG
   `[Unreleased]` items under the new version.
2. CI green, owner merges (squash).
3. From an up-to-date `main`: `claude plugin tag . --dry-run`, then `claude plugin tag . --push`
   (creates annotated tag `<plugin-name>--v<version>`, checks plugin.json and marketplace agree,
   refuses dirty tree). Optionally also `git tag -a vX.Y.Z`.
4. `gh release create <tag> --title "vX.Y.Z" --notes-file <changelog section> --verify-tag`.
5. README install instructions point at the tag: `/plugin marketplace add RachanMurthy/XqclRoblox@<tag>`
   (CLI accepts `owner/repo@ref` or `owner/repo#ref`). Cautious users pin `ref` to the full commit SHA
   in `extraKnownMarketplaces` (needs Claude Code v2.1.324+). If the marketplace lists plugins from
   other repos, pin those entries with `sha` too.
6. Never force-move a tag (tag ruleset blocks it); fix forward with a new PATCH release.

## 5. Governance light

- **Roles** (GOVERNANCE.md): Owner/maintainer (admin, sole merger and releaser); Triager (GitHub
  "Triage" role: label, close, no merge) granted after sustained good contributions; Contributors.
  AI agents act only through the owner's or a bot account with Write at most, never Admin.
- **Labels**: `bug`, `skill-request`, `enhancement`, `docs`, `needs-triage`, `needs-info`,
  `good first issue`, `help wanted`, `security-reviewed` (maintainer-only meaning),
  `risk:hooks-or-scripts`, `breaking-change`, `wontfix`, `duplicate`, `ai-assisted`.
  Create with `gh label create "<name>" --color <hex> --description "<text>" -R RachanMurthy/XqclRoblox`.
- **Triage**: weekly pass; every new issue gets a type label or `needs-info` within 7 days; stale
  `needs-info` closed after 30 days (manual or `actions/stale` pinned by SHA).
- **good first issue**: docs fixes, template examples, new Roblox doc citations; never hooks,
  scripts, manifests or CI.
- **ROADMAP.md**: three columns Now / Next / Later, linked to issues or a GitHub Project; reviewed
  at each MINOR release.
- **Discussions** categories: Announcements (maintainer-only), Q&A, Ideas, Show and tell.

## Sources
- https://choosealicense.com/licenses/apache-2.0/ ; https://choosealicense.com/non-software/
- https://www.contributor-covenant.org/ ; https://ethicalsource.dev/blog/contributor-covenant-3 ;
  https://www.djangoproject.com/weblog/2026/apr/15/contributor-covenant-adoption/
- https://developercertificate.org/ ; https://github.com/apps/dco ; https://github.com/dcoapp/app ;
  https://github.com/cncf/dco2
- https://keepachangelog.com/en/1.1.0/ ; https://semver.org/spec/v2.0.0.html ; https://opensource.guide/
- https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file
- https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository
- https://docs.github.com/en/rest/repos/rules?apiVersion=2022-11-28
- https://docs.github.com/en/rest/repos/repos ; https://docs.github.com/en/rest/actions/permissions
- https://cli.github.com/manual/gh_repo_edit
- https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target
- https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks
- https://github.blog/changelog/2025-08-15-github-actions-policy-now-supports-blocking-and-sha-pinning-actions/
- https://github.blog/changelog/2025-11-07-actions-pull_request_target-and-environment-branch-protections-changes/
- https://github.blog/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/
- https://github.blog/changelog/2026-09-17-workflow-execution-protections-in-github-actions-generally-available/
- https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/
- https://github.blog/changelog/2026-02-13-new-repository-settings-for-configuring-pull-request-access/
- https://github.blog/open-source/maintainers/how-pull-request-limits-are-cutting-down-the-noise/
- https://github.blog/changelog/2026-06-29-restrict-issue-creation-to-collaborators-only/
- https://code.claude.com/docs/en/plugins/manifest-reference.md
- https://code.claude.com/docs/en/plugins/cli-reference.md (plugin validate, plugin tag)
- https://code.claude.com/docs/en/plugins/marketplace-reference.md
- https://code.claude.com/docs/en/skills.md ; https://code.claude.com/docs/en/sub-agents.md
- https://agentskills.io/specification (skills-ref validate)
- https://github.com/lycheeverse/lychee-action ; https://github.com/DavidAnson/markdownlint-cli2-action
- https://docs.zizmor.sh/integrations/
