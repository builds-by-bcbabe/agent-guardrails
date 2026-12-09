# agent-guardrails

An [APM](https://github.com/microsoft/apm) package of guardrails for coding agents: a scanner that stops secrets and personal data leaking out of agent skills and files, two pull-request skills, and a hook that reminds the agent to run a review chain when a PR comes up. Skills are Markdown, scripts are Python standard library only.

## Install
```bash
apm install builds-by-bcbabe/agent-guardrails#v0.1.0 -t claude
```
Commit `apm.yml` and `apm.lock.yaml`. A fresh clone rebuilds with `apm install --frozen`.

## What is in it
| Primitive | Name | What it does |
|---|---|---|
| Skill | `skill-gate` | Scans a skill or folder for credentials, home paths, emails, phone numbers and your own banned terms, and checks `SKILL.md` structure. |
| Skill | `pr-description` | Drafts a PR description from the branch's commits and diff. Never opens or pushes the PR. |
| Skill | `pr-review` | Read-only structured review: correctness, security, tests, performance, scope. Blockers first. |
| Hook | `secrets-guard` | Before a Write or Edit, blocks the change if the new text contains a credential, and tells the agent to reference the secret by name instead. Allows everything else. Bad input does not block. |
| Hook | `pr-review-chain` | On a prompt that mentions a PR, or on `gh pr create`, shows the review chain. At most once per 30 minutes per session. It never blocks anything. |

The chain is in `chain.json` next to the hook script. Edit the steps there; no code change needed.

## Checked
- 31 tests, standard library only: 11 for the scanner, 9 for the review hook, 5 for the secrets hook, 6 for the package layout.
- A secret and personal-data scan over every file, and a structure check on each skill.
- Installed into a clean scratch project with APM 0.40.0 (local-path install, Claude target, macOS): 3 skills and 2 hooks deployed, the registered hook command ran and produced the reminder, and a frozen reinstall verified against the lockfile.

## Limits
- **The hook is a reminder, not a control.** The agent can ignore it. The only hard rule it states is "do not push, open or merge without approval", and that is an instruction, not enforcement.
- **APM deployed the hook without an approval step** in the install test, because the project had no executables policy. `apm approve --pending` listed it as unapproved. If you want hooks gated, set an executables policy first.
- **`apm audit` warns about `chain.json`** ("missing native hook container"). It is a config file beside the hook, not a hook. The warning is noise.
- **Claude only.** The hook file uses Claude's hook format. It was not tested on Copilot, Cursor or other targets.
- **`secrets-guard` can block a write, and it is narrow.** It reads only the content of Write and the new text of Edit. A MultiEdit call or a shell command that writes a file (a heredoc, for example) is not inspected, and a secret in an unusual format can pass. It is a safety net, not a guarantee.
- **Scanner limits** are in the `skill-gate` repo README: pattern matching, not proof.
- Tested on APM 0.40.0 only. APM's manifest spec was a working draft when this was written.

## Tests
```bash
for t in test_skillgate test_hook test_package test_secrets_hook; do python3 -I tests/$t.py; done
```

## License
MIT. The PR skills and the review-chain hook were co-built.
