---
name: pr-description
description: Use when the user wants a pull request description written from the current branch, such as "write the PR description", "describe this PR" or "summarize my branch for review". Reads the branch's commits and diff and drafts a structured description. Never pushes or opens the PR.
allowed-tools: Bash, Read
---

# PR description

Draft a pull request description from what is actually on the branch.

## Steps
1. Find the base branch (`main` or `master`, or what the user names). Run `git log --oneline BASE..HEAD` and `git diff --stat BASE...HEAD`. Read the diff for anything the stat does not explain.
2. Write the description in this shape:
   - **Summary:** one or two sentences: what changed and why.
   - **Changes:** short bullets grouped by area, not one per file.
   - **How it was tested:** only commands that were run in this session or that the commit history shows. If nothing was run, say "not tested yet".
   - **Risks and rollback:** what could break, what to watch, how to revert.
   - **Not in this PR:** known gaps or follow-ups.
3. Show the draft. Stop. The user decides whether to open the PR.

## Rules
- Describe the diff, not the intention. If the commits and the diff disagree, say so.
- Never claim tests passed unless you saw them pass.
- Do not push, open, edit or merge a PR. Do not paste secrets, tokens or personal data into the description; if the diff contains one, say so and stop.
