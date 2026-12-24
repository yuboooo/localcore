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

    def test_chat_lifecycle(self):
        path = self.cfg.parent / "AGENTS.md"
        self.assertFalse(path.exists())
        original = b"User rules\r\nKeep this"
        path.write_bytes(original)
        self.runcli("install.py","--codex-chat")
        self.runcli("install.py")
        self.assertEqual(path.read_text().count("<!-- LocalCore chat -->"), 1)
        self.assertIn("context ID --map",path.read_text())
        self.assertIn("✓ LocalCore",path.read_text())
        self.runcli("install.py","--no-codex-chat")
        self.assertEqual(path.read_bytes(),original)
        self.runcli("install.py","--codex-chat")
        self.runcli("install.py","--uninstall")
        self.assertEqual(path.read_bytes(),original)

    def test_chat_safe_removal(self):
        path = self.cfg.parent / "AGENTS.md"
        self.runcli("install.py","--codex-chat")
        self.runcli("install.py","--uninstall")
        self.assertFalse(path.exists())
        self.runcli("install.py","--codex-chat")
        edited = path.read_text().replace("Reads stay quiet.", "My own rule.")
        path.write_text(edited)
        self.runcli("install.py",fail=True)
        self.assertEqual(path.read_text(),edited)

    def test_receipt_signal(self):
        (self.home/"film").mkdir()
        self.runcli("localcore","register","film",str(self.home/"film"))
        def save(text, *args):
            return self.runcli("localcore","note","film","decision",text,
                               "--source","discussion",*args).strip()
        self.assertTrue(save("one").endswith("decision.md"))
        self.assertEqual(save("one"),"unchanged")
        save("two")
        self.assertTrue(save("two","--replace","one").endswith("decision.md"))
