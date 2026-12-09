---
name: skill-gate
description: Use when the user wants to check a skill before sharing or publishing it, scan files for secrets, or set up hooks that block secrets from being written. Checks frontmatter, allowed-tools, personal paths, emails, phone numbers, banned terms and credentials. Triggers include "check this skill", "is this skill safe to publish", "scan for secrets", "run the gate".
allowed-tools: Read, Bash, Glob
---

# skill-gate

One job: stop a skill from leaking personal data, credentials or broken metadata before it is shared. Read-only; it reports and never edits.

## Run it
- Check one skill or a whole folder of skills: `python3 -I scripts/skillgate.py check <path>`
- Scan any files or folders for secrets: `python3 -I scripts/skillgate.py scan <path>`
- Exit code 1 means at least one error. Warnings do not fail the run.

## What it checks
1. Frontmatter: `name` matches the folder; `description` exists and says when to use it.
2. If the instructions run shell commands, `allowed-tools` exists and includes Bash.
3. Anything that sends, posts, deletes or pays also says to ask, confirm or draft first (warning).
4. Every text file in the folder: absolute home paths, email addresses, phone numbers, credentials, and your own banned terms.

## Your banned terms stay local
Employer names, usernames and internal system names go one per line in `~/.config/skill-gate/banned-terms.txt`. That file is never part of the repo, so the repo itself stays clean.

## Hooks (optional, off until registered)
- `hook-secrets`: PreToolUse on Write and Edit. Blocks a write that contains a credential.
- `hook-skill`: PostToolUse on Write and Edit. Reports problems the moment a SKILL.md is saved.
See `README.md` for the exact settings snippet. Registering hooks changes settings, so ask the user first.

## When a check fails
Show the finding (values are redacted), say which file and line, and propose the fix. Do not edit the skill unless the user asks.

## Tests
`python3 -I tests/test_skillgate.py` from this folder.
