import json, shlex, subprocess
import test_loop


class ClientTests(test_loop.Fixture):

    def test_both_configs(self):
        film = self.home / "A film"
        film.mkdir()
        self.runcli("localcore","register","film",str(film))
        self.runcli("localcore","note","film","experiment","hold the frame","--source","review")
        for name in [".codex/hooks.json",".claude/settings.json"]:
            cfg = self.home/name
            self.assertTrue((cfg.parent/"skills/localcore/SKILL.md").is_file())
            for event in ["SessionStart","UserPromptSubmit"]:
                command = json.loads(cfg.read_text())["hooks"][event][-1]["hooks"][0]["command"]
                payload = json.dumps(dict(cwd=str(film),hook_event_name=event))
                out = subprocess.check_output(shlex.split(command),input=payload,env=self.env,text=True)
                result = json.loads(out)["hookSpecificOutput"]
                self.assertEqual(result["hookEventName"],event)
                self.assertNotIn("hold the frame", result["additionalContext"])
                self.assertIn("projects/film/INDEX.md", result["additionalContext"])
                self.assertIn("hold the frame", self.runcli("localcore","context","film"))

    def test_edited_file_preserved(self):
        path = self.home / ".claude/skills/localcore/SKILL.md"
        path.write_text("user change")
        self.runcli("install.py",fail=True)
        self.assertEqual(path.read_text(),"user change")
