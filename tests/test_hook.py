"""Run: python3 -I tests/test_hook.py  (from the pr-review-chain folder)."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / ".apm" / "hooks" / "scripts" / "pr_chain_reminder.py"
CHAIN = Path(__file__).resolve().parent.parent / ".apm" / "hooks" / "scripts" / "chain.json"


class Hook(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp()
        self.env = dict(os.environ, PR_CHAIN_STATE_DIR=self.state, PR_CHAIN_CONFIG=str(CHAIN))

    def run_(self, payload, env=None, raw=None):
        data = raw if raw is not None else json.dumps(payload)
        return subprocess.run([sys.executable, "-I", str(HOOK)], input=data, text=True, capture_output=True, env=env or self.env)

    def test_pr_prompt_injects_chain(self):
        r = self.run_({"prompt": "please review my PR", "session_id": "s1"})
        self.assertEqual(r.returncode, 0)
        self.assertIn("PR review chain", r.stdout)
        self.assertIn("pr-review skill", r.stdout)
        self.assertIn("Do not push, open or merge", r.stdout)

    def test_unrelated_prompt_is_silent(self):
        for p in ("plan the sprint", "improve the prompt", "what is for lunch"):
            self.assertEqual(self.run_({"prompt": p, "session_id": "s2"}).stdout, "", p)

    def test_cooldown_per_session(self):
        self.assertNotEqual(self.run_({"prompt": "open a pull request", "session_id": "a"}).stdout, "")
        self.assertEqual(self.run_({"prompt": "open a pull request", "session_id": "a"}).stdout, "")
        self.assertNotEqual(self.run_({"prompt": "open a pull request", "session_id": "b"}).stdout, "")

    def test_gh_pr_create_nudges_without_blocking(self):
        r = self.run_({"tool_input": {"command": "gh pr create --title x"}})
        self.assertEqual(r.returncode, 0)
        self.assertIn("does not block", json.loads(r.stdout)["systemMessage"])

    def test_other_bash_is_silent(self):
        self.assertEqual(self.run_({"tool_input": {"command": "git status"}}).stdout, "")

    def test_bad_input_fails_safe(self):
        for raw in ("not json", "", "[1,2]", "null"):
            r = self.run_(None, raw=raw)
            self.assertEqual((r.returncode, r.stdout), (0, ""), raw)

    def test_missing_config_fails_safe(self):
        env = dict(self.env, PR_CHAIN_CONFIG="/nonexistent/chain.json")
        r = self.run_({"prompt": "review this PR", "session_id": "s9"}, env=env)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_unwritable_state_dir_still_works(self):
        env = dict(self.env, PR_CHAIN_STATE_DIR="/nonexistent/dir")
        r = self.run_({"prompt": "review this PR", "session_id": "s8"}, env=env)
        self.assertEqual(r.returncode, 0)
        self.assertIn("PR review chain", r.stdout)

    def test_session_id_is_sanitised(self):
        self.run_({"prompt": "review this PR", "session_id": "../../evil"})
        self.assertEqual([p.name for p in Path(self.state).iterdir()], ["pr-chain-reminder-evil"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
