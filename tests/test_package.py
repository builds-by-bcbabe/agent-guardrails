"""Run: python3 -I tests/test_package.py  (from the repo root). Standard library only."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APM = ROOT / ".apm"


def manifest():
    text = (ROOT / "apm.yml").read_text(encoding="utf-8")
    return {k: v.strip() for k, v in re.findall(r"^(\w+):\s*(.+)$", text, re.M)}


class Package(unittest.TestCase):
    def test_manifest_has_required_fields(self):
        m = manifest()
        self.assertEqual(m["name"], "agent-guardrails")
        self.assertRegex(m["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(m["license"], "MIT")

    def test_each_skill_matches_its_folder(self):
        skills = sorted(p for p in (APM / "skills").iterdir() if p.is_dir())
        self.assertGreaterEqual(len(skills), 3)
        for d in skills:
            head = (d / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
            self.assertIn(f"name: {d.name}\n", head + "\n", d.name)
            self.assertRegex(head, r"description: .*[Uu]se when", d.name)

    def test_hook_json_is_valid_and_commands_exist(self):
        files = sorted((APM / "hooks").glob("*.json"))
        self.assertEqual([f.name for f in files], ["pr-review-chain.json", "secrets-guard.json"])
        events = set()
        for f in files:
            hooks = json.loads(f.read_text(encoding="utf-8"))["hooks"]
            events |= set(hooks)
            for entries in hooks.values():
                for e in entries:
                    for h in e["hooks"]:
                        script = [w for w in h["command"].split() if w.endswith(".py")][0]
                        self.assertTrue((f.parent / script).exists(), script)
        self.assertEqual(events, {"UserPromptSubmit", "PreToolUse"})

    def test_chain_config_has_steps(self):
        cfg = json.loads((APM / "hooks" / "scripts" / "chain.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cfg["steps"]), 5)
        self.assertIn("Do not push", cfg["prompt_instruction"])

    def test_no_deployed_or_cache_folders_committed(self):
        for name in ("apm_modules", ".claude", ".github", ".agents"):
            self.assertFalse((ROOT / name).exists(), name)

    def test_license_present(self):
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
