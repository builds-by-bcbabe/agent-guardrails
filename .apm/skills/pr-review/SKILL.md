---
name: pr-review
description: Use when the user wants a structured review of a pull request or a set of changes, such as "review this PR", "check my diff" or "review before I merge". Checks correctness, security, test coverage, performance and scope, and reports findings with blockers first. Read-only; never posts comments or approves.
allowed-tools: Bash, Read, Grep
---

# PR review

A structured, read-only review of a diff.

## Steps
1. Get the change: `git diff BASE...HEAD` (or the PR diff the user points to) and the list of changed files. Read each changed file around the edit, not just the hunk.
2. Check each dimension and note what you looked at:
   - **Correctness:** does the code do what the description or ticket says? Edge cases, error paths, off-by-one, null and empty input.
   - **Security:** secrets, injection, unsafe file or network use, permissions, untrusted input.
   - **Tests:** is each new behavior covered? Run the tests if you can and say what happened.
   - **Performance:** loops over large inputs, repeated I/O, missing limits.
   - **Scope:** unrelated changes, leftover debug code, files that should not be committed.
3. Report findings blockers first. For each: `file:line`, what is wrong, why it matters, and a suggested fix. Label each as Observed (you saw it in code or output) or Inferred (a reasonable guess).
4. End with what you did not check.

## Rules
- Read-only. Do not edit files, post review comments, approve or merge.
- Do not report style preferences as blockers.
- If there is nothing wrong, say so plainly and list what you checked.
