#!/usr/bin/env python3
"""Claude Code hook: remind the agent to run a PR review chain, and never block anything.

Events:
  UserPromptSubmit  A prompt that mentions a PR adds the chain as context (at most once per cooldown per session).
  PreToolUse (Bash) A `gh pr create` command shows the chain as a nudge. It does not block the command.
The chain lives in chain.json (override with PR_CHAIN_CONFIG). Standard library only. Always exits 0.
Missing config, bad input or file errors mean no reminder, never a failure.
"""
import json
import os
import re
import sys
import tempfile
import time

COOLDOWN_SECONDS = 30 * 60
PR_MENTION = re.compile(r"\bprs?\b|pull request|code review|review chain", re.I)
HERE = os.path.dirname(os.path.abspath(__file__))


def load_chain():
    path = os.environ.get("PR_CHAIN_CONFIG")
    if not path:
        near = os.path.join(HERE, "chain.json")  # packaged layout: config beside the script
        path = near if os.path.exists(near) else os.path.join(HERE, "..", "chain.json")
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        steps = [str(s) for s in cfg.get("steps", []) if str(s).strip()]
        if not steps:
            return None, None
        text = str(cfg.get("title", "PR review chain")) + "\n" + "\n".join(f"  {i}. {s}" for i, s in enumerate(steps, 1))
        return str(cfg.get("prompt_instruction", "")), text
    except (OSError, ValueError, AttributeError):
        return None, None


def read_event():
    try:
        ev = json.load(sys.stdin)
        return ev if isinstance(ev, dict) else {}
    except Exception:
        return {}


def state_file(session_id):
    base = os.environ.get("PR_CHAIN_STATE_DIR") or tempfile.gettempdir()
    safe = re.sub(r"[^A-Za-z0-9_-]", "", str(session_id or "")) or "nosession"
    return os.path.join(base, f"pr-chain-reminder-{safe}")


def reminded_recently(path):
    try:
        return time.time() - os.path.getmtime(path) < COOLDOWN_SECONDS
    except OSError:
        return False


def mark_reminded(path):
    try:
        open(path, "w").close()
    except OSError:
        pass


def on_prompt(event):
    if not PR_MENTION.search(str(event.get("prompt", ""))):
        return
    instruction, chain = load_chain()
    if not chain:
        return
    path = state_file(event.get("session_id"))
    if reminded_recently(path):
        return
    mark_reminded(path)
    print(instruction + "\n\n" + chain)


def on_tool_call(event):
    command = str((event.get("tool_input") or {}).get("command", ""))
    if "gh pr create" not in command:
        return
    _, chain = load_chain()
    if chain:
        print(json.dumps({"systemMessage": chain + "\n(nudge only: does not block gh pr create)"}))


def main():
    event = read_event()
    if "prompt" in event:
        on_prompt(event)
    else:
        on_tool_call(event)
    return 0


if __name__ == "__main__":
    sys.exit(main())
