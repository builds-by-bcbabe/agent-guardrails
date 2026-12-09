"""Tests for skillgate.py. Run: python3 -I tests/test_skillgate.py  (from the skill-gate folder).
Fake credentials are built at runtime so this file never contains a scannable secret."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SCRIPT = HERE / ".apm" / "skills" / "skill-gate" / "scripts" / "skillgate.py"

FAKE_GH = "gh" + "p_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"  # built in pieces on purpose
FAKE_AWS = "AK" + "IA" + "ABCDEFGH12345678"

GOOD = """---
name: demo
description: Use when the user wants a demo. Does one harmless thing and drafts before anything is sent.
allowed-tools: Read, Bash
---
# Demo
Run `python3 demo.py` then draft the result. Ask before sending.
"""


def run(*args, stdin=None, env=None):
    e = dict(os.environ, **(env or {}))
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], input=stdin, text=True,
                          capture_output=True, env=e)


def make_skill(tmp, name="demo", text=GOOD, extra=None):
    d = Path(tmp) / name
    d.mkdir()
    (d / "SKILL.md").write_text(text)
    for fn, body in (extra or {}).items():
        (d / fn).write_text(body)
    return d


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.banned = Path(self.tmp) / "banned.txt"
        self.banned.write_text("acmecorp\n")
        self.env = {"SKILL_GATE_BANNED": str(self.banned)}

    def test_clean_skill_passes(self):
        d = make_skill(self.tmp)
        r = run("check", str(d), env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PASS", r.stdout)

    def test_name_mismatch_fails(self):
        d = make_skill(self.tmp, text=GOOD.replace("name: demo", "name: other"))
        self.assertEqual(run("check", str(d), env=self.env).returncode, 1)

    def test_shell_without_bash_fails(self):
        d = make_skill(self.tmp, text=GOOD.replace("allowed-tools: Read, Bash", "allowed-tools: Read"))
        r = run("check", str(d), env=self.env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Bash", r.stdout)

    def test_shell_without_allowed_tools_fails(self):
        d = make_skill(self.tmp, text=GOOD.replace("allowed-tools: Read, Bash\n", ""))
        self.assertEqual(run("check", str(d), env=self.env).returncode, 1)

    def test_home_path_email_phone_and_banned_term_fail(self):
        extra = {"notes.md": "see /" + "Users/someone/work, mail a.person" + "@realmail.io, call 404-555-" + "0134, AcmeCorp rules"}
        d = make_skill(self.tmp, extra=extra)
        out = run("check", str(d), env=self.env).stdout
        self.assertIn("absolute home path", out)
        self.assertIn("email address", out)
        self.assertIn("phone number", out)
        self.assertIn("banned term", out)

    def test_secret_in_skill_fails_and_is_redacted(self):
        d = make_skill(self.tmp, extra={"cfg.json": json.dumps({"token": FAKE_GH})})
        r = run("check", str(d), env=self.env)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn(FAKE_GH, r.stdout)

    def test_placeholders_are_not_secrets(self):
        d = make_skill(self.tmp, extra={"cfg.md": 'api_key = "YOUR_API_KEY_HERE_1234567890"'})
        self.assertEqual(run("check", str(d), env=self.env).returncode, 0)

    def test_scan_finds_and_clean(self):
        f = Path(self.tmp) / "a.txt"
        f.write_text("key " + FAKE_AWS)
        self.assertEqual(run("scan", str(f)).returncode, 1)
        f.write_text("nothing here")
        self.assertEqual(run("scan", str(f)).returncode, 0)

    def test_hook_secrets_blocks_write(self):
        payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "x.env", "content": "K=" + FAKE_AWS}})
        r = run("hook-secrets", stdin=payload)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(FAKE_AWS, r.stderr)

    def test_hook_secrets_allows_clean_write_and_example_files(self):
        ok = json.dumps({"tool_input": {"file_path": "x.md", "content": "hello"}})
        self.assertEqual(run("hook-secrets", stdin=ok).returncode, 0)
        ex = json.dumps({"tool_input": {"file_path": "x.env.example", "content": FAKE_AWS}})
        self.assertEqual(run("hook-secrets", stdin=ex).returncode, 0)

    def test_hook_skill_reports_errors_only_for_skill_md(self):
        d = make_skill(self.tmp, text=GOOD.replace("name: demo", "name: other"))
        bad = json.dumps({"tool_input": {"file_path": str(d / "SKILL.md")}})
        self.assertEqual(run("hook-skill", stdin=bad, env=self.env).returncode, 2)
        other = json.dumps({"tool_input": {"file_path": str(d / "notes.md")}})
        self.assertEqual(run("hook-skill", stdin=other, env=self.env).returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
