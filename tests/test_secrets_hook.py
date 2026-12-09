"""Run: python3 -I tests/test_secrets_hook.py  (from the repo root). Standard library only."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / ".apm" / "hooks" / "scripts" / "skillgate.py"
SKILL_COPY = ROOT / ".apm" / "skills" / "skill-gate" / "scripts" / "skillgate.py"
FAKE = "gh" + "p_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"  # built at runtime so this file passes its own scan


def run(payload=None, raw=None):
    data = raw if raw is not None else json.dumps(payload)
    return subprocess.run([sys.executable, "-I", str(HOOK), "hook-secrets"], input=data, text=True, capture_output=True)


class SecretsHook(unittest.TestCase):
    def test_write_with_a_credential_is_blocked(self):
        r = run({"tool_name": "Write", "tool_input": {"file_path": "x.py", "content": "token = '%s'\n" % FAKE}})
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(FAKE, r.stdout + r.stderr)

    def test_edit_with_a_credential_is_blocked(self):
        r = run({"tool_name": "Edit", "tool_input": {"file_path": "x.py", "new_string": "k = '%s'" % FAKE}})
        self.assertEqual(r.returncode, 2)

    def test_clean_write_is_allowed(self):
        r = run({"tool_name": "Write", "tool_input": {"file_path": "x.py", "content": "print('hello')\n"}})
        self.assertEqual(r.returncode, 0)

    def test_bad_input_does_not_block(self):
        for raw in ("not json", ""):
            self.assertEqual(run(raw=raw).returncode, 0, raw)

    def test_hook_copy_matches_the_skill_copy(self):
        self.assertEqual(HOOK.read_bytes(), SKILL_COPY.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
