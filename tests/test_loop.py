import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]


class Fixture(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home = Path(d.name).resolve()
        self.env = dict(HOME=str(self.home),PATH=os.environ["PATH"])
        self.cfg = self.home / ".codex/hooks.json"
        self.cfg.parent.mkdir()
        self.old = {"hooks":{"SessionStart":[{"hooks":[]}]}}
        self.cfg.write_text(json.dumps(self.old))
        self.runcli("install.py")

    def runcli(self, *args, stdin="", fail=False):
        r = subprocess.run([sys.executable, *args], cwd=SRC, env=self.env, input=stdin,
                           text=True, capture_output=True)
        self.assertEqual(r.returncode != 0, fail, r.stderr)
        return r.stdout


class Loop(Fixture):
    def test_install(self):
        self.runcli("install.py")
        self.assertEqual(len(json.loads(self.cfg.read_text())["hooks"]["SessionStart"]),2)
        self.runcli("install.py","--uninstall")
        self.assertEqual(json.loads(self.cfg.read_text()),self.old)
        self.assertFalse((self.home/".local/bin/localcore").exists())

    def test_scope(self):
        a = self.home / "project a"
        b = a / "b"
        b.mkdir(parents=True)
        for name,path in (("one",a),("two",b)):
            self.runcli("localcore","register",name,str(path))
        self.runcli("localcore","register","one",str(b),fail=True)
        for kind in ("pending","decision","decision"):
            self.runcli("localcore","note","one",kind,kind+" test","--source","user")
        def hook(path):
            return self.runcli("localcore","hook",stdin=json.dumps(dict(cwd=str(path),hook_event_name="UserPromptSubmit")))
        self.assertEqual(hook(self.home),"")
        self.assertNotIn("decision test",hook(b))
        self.assertNotIn("pending test",hook(a))
        self.assertNotIn("decision test",hook(a))
        self.assertIn("projects/one/INDEX.md",hook(a))
        self.assertEqual(self.runcli("localcore","context","one").count("decision test"),1)
        self.assertNotIn("pending test",self.runcli("localcore","export","one"))
        self.assertEqual(self.runcli("localcore","hook",stdin="bad"),"")
        self.runcli("install.py","--uninstall")
        self.assertIn("decision test",self.runcli("localcore","context","one"))

    def test_snapshot(self):
        edit = self.home / "edit"
        (edit/"cuts").mkdir(parents=True)
        (edit/"work/app").mkdir(parents=True)
        (edit/"work/app/context.json").write_text('{"cut":"a"}')
        (edit/"project.toml").touch()
        cut = edit/"cuts/a.yaml"
        cut.write_text("original")
        exe = self.home/".local/bin/localcut"
        exe.write_text("""#!/bin/sh
echo '[status] {"cut":"a","timeline":{"shots":2}}'
""")
        exe.chmod(0o700)
        self.runcli("localcore","register","film",str(edit))
        self.runcli("localcore","sync","film")
        def changed():
            return json.loads(self.runcli("localcore","context","film"))["localcut"]["refresh_cut"]
        self.assertFalse(changed())
        cut.write_text("revision")
        self.assertTrue(changed())


if __name__ == "__main__":
    unittest.main()
