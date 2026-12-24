import json
import hashlib
import re
import zipfile
import test_loop


class Portable(test_loop.Fixture):
    def setUp(self):
        super().setUp()
        self.root = self.home / ".local/share/localcore"
        self.runcli("localcore","register","p",str(self.home/".codex"))
        self.runcli("localcore","register","q",str(self.home/".claude"))
        self.runcli("localcore","domain","p","film")

    def note(self,text,*args):
        return self.runcli("localcore","note","p","decision",text,"--source","test",*args)

    def test_scope_and_correction(self):
        self.note("shared","--scope","personal")
        self.note("camera","--scope","domain")
        self.note("old")
        self.note("new","--replace","old")
        self.note("new")
        out=self.runcli("localcore","handoff","p","--to","claude")
        self.assertNotIn("old",out)
        self.assertEqual(out.count("new"),1)
        self.assertIn("camera",out)
        other=self.runcli("localcore","context","q")
        self.assertNotIn("camera",other)
        self.assertIn("shared",other)
        self.assertNotIn("shared",self.runcli("localcore","export","p"))

    def test_snapshot_repeat_and_portability(self):
        self.note("before")
        rev=self.runcli("localcore","versions").split()[0]
        self.note("after","--replace","before")
        self.runcli("localcore","backup")
        before=self.runcli("localcore","versions")
        self.runcli("localcore","init")
        self.assertEqual(self.runcli("localcore","versions"),before)
        path=self.home/"portable.zip"
        self.runcli("localcore","bundle",str(path),"--revision",rev)
        self.runcli("localcore","restore",str(path))
        folder=next((self.root/"imports").iterdir())
        self.assertIn("before",(folder/"projects/p/decision.md").read_text())
        self.runcli("localcore","adopt","p",folder.name)
        self.assertIn("after",self.runcli("localcore","context","p"))
        (self.root/"projects/p/decision.md").unlink()
        self.runcli("localcore","adopt","p",folder.name)
        self.assertIn("before",self.runcli("localcore","context","p"))

    def test_untrusted_archives(self):
        path=self.home/"bad.zip"
        for key,digest in (("projects/../../escape.md",hashlib.sha256(b"x").hexdigest()),
                           ("projects/p/brief.md","incorrect")):
            with zipfile.ZipFile(path,"w") as z:
                z.writestr(key,b"x")
                z.writestr("manifest.json",json.dumps({key:digest}))
            self.runcli("localcore","restore",str(path),fail=True)
        self.assertFalse((self.root/"imports").exists())

    def test_native_incremental(self):
        native=self.home/".codex/AGENTS.md"
        native.write_text("first")
        (self.home/".claude/CLAUDE.md").write_text("api_key=ABCDEFGH")
        (self.home/".codex/sessions").mkdir()
        (self.home/".codex/sessions/demo.jsonl").write_text("private chat")
        self.runcli("localcore","init")
        idx=self.root/"archive/index.json"
        prev=json.loads(idx.read_text())
        self.assertEqual(prev["skipped"],1)
        self.assertEqual(sorted(prev["files"]),["domains.json","native/codex/AGENTS.md"])
        native.write_text("second")
        payload=json.dumps(dict(cwd=str(self.home),hook_event_name="SessionStart",prompt="private prompt"))
        self.assertEqual(self.runcli("localcore","hook",stdin=payload),"")
        self.assertNotEqual(prev["files"],json.loads(idx.read_text())["files"])
        for f in (self.root/"archive/objects").iterdir():
            self.assertNotIn("private",f.read_text())

    def test_view(self):
        text="</script><script>alert(1)</script>"
        self.note(text)
        self.runcli("localcore","checkpoint","p","codex","partial","first page")
        self.runcli("localcore","view","--no-open")
        html=(self.root/"overview.html").read_text()
        self.assertNotIn(text,html)
        payload=json.loads(re.search('id="data">(.*?)</script>',html).group(1))
        self.assertEqual(payload["projects"][0]["notes"][0]["text"],text)
        self.assertEqual(payload["projects"][0]["history"]["codex"]["status"],"partial")

    def test_queue_resume(self):
        sessions=self.home/".codex/sessions"
        sessions.mkdir()
        key="a"*32
        f=sessions/"a.jsonl"
        meta={"type":"session_meta","payload":{"cwd":str(self.home/".codex"),"id":key}}
        f.write_text(json.dumps(meta)+"\nprivate user data")
        def queue(*args):
            return json.loads(self.runcli("localcore","history","p",*args))
        self.assertEqual(queue()["next_ids"],[key])
        self.assertEqual(queue("--covered",key)["pending"],0)
        self.runcli("localcore","history","q","--covered",key,fail=True)
        f.write_text(f.read_text()+" updated")
        self.assertEqual(queue()["pending"],1)
        self.assertNotIn("private",(self.root/"projects/p/.sessions.json").read_text())

    def test_skill_pin(self):
        provider=self.home/".codex/skills"
        dest=self.home/"skill"
        dest.mkdir()
        (dest/"SKILL.md").write_text("approved")
        link=provider/"other"
        link.symlink_to(dest)
        self.runcli("localcore","pin-skill","codex","other")
        index=self.root/"archive/index.json"
        self.assertIn("other/SKILL.md",index.read_text())
        link.unlink()
        link.symlink_to(provider/"localcore")
        self.runcli("localcore","backup")
        self.assertNotIn("other/SKILL.md",index.read_text())
