# Security policy

This repository ships instructions that other people's AI agents read and follow. A harmful line in
a skill can do real damage on someone else's computer, so we treat unsafe content as a security
issue, not just a bug.

## Supported versions

Only the latest release tag and the `main` branch receive fixes. If you installed from an older
tag, update to the latest release first.

## How to report

Please report privately through GitHub: open the repository's **Security** tab and choose
**Report a vulnerability**. You can also go straight to
<https://github.com/RachanMurthy/XqclRoblox/security/advisories/new>.

Do not open a public issue, discussion or pull request for a security problem. A public report
shows the problem to everyone before a fix exists.

We aim to acknowledge a report within 7 days and will keep you updated until it is resolved. If
you want credit in the advisory, tell us the name to use.

## What counts as a security issue here

Anything in this repository that could make an AI agent act against the person using it. For
example:

- **Hidden instructions**: text the person cannot easily see, such as HTML comments, zero-width or
  bidirectional Unicode characters, white-on-white text, or instructions buried in an unrelated
  file.
- **Encoded content**: base64 or other encoded blobs that hide what the agent is told to do.
- **Data exfiltration**: anything that sends files, code, credentials, environment variables or
  personal data to a server the person did not knowingly choose.
- **Destructive commands**: deleting files or history, force-pushing, wiping folders, editing the
  registry, or similar, without a clear confirmation step that the person sees and agrees to.
- **Permission changes**: instructions to switch permission modes, skip permission prompts, add
  allow rules, or otherwise widen what the agent may do without asking.
- **Download and run**: piping a downloaded script into a shell, or running code fetched from the
  network.
- **Prompt injection**: wording that tells the agent to set aside the instructions it already has, hide actions
  from the person, or act without asking.
- **Manifest tricks**: changes to `.claude-plugin/` files that point the install at a different
  source, or that add components the person was not told about.
- **Leaked secrets**: keys, tokens or passwords committed to the repository.

## Out of scope

- Bugs in the Roblox platform or Roblox Studio (report them to Roblox).
- Bugs in Claude Code itself (report them to Anthropic).
- Problems in third-party plugins the kit offers to install, such as `savvy-flow` or the official
  Roblox Studio plugin (report them to their maintainers). If the kit's install steps for those are
  unsafe, that part is in scope.

## How we prevent problems

Every change is reviewed line by line by a human maintainer before it is merged. Automatic checks
(`scripts/validate_kit.py` and `scripts/scan_risky.py`) flag risky patterns, and a flagged pull
request cannot pass until a maintainer has looked at it and applied the `security-reviewed` label.
Install the kit from a tagged release so you only receive reviewed content.
