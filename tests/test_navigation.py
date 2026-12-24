import json
import test_loop


class Navigation(test_loop.Fixture):
    def setUp(self):
        super().setUp()
        self.root = self.home/".local/share/localcore"
        self.folder = self.root/"projects/demo"
        self.runcli("localcore","register","demo",str(self.home/".codex"))
        self.runcli("localcore","domain","demo","arts")

    def hook(self):
        return self.runcli("localcore","hook",stdin=json.dumps(
            dict(hook_event_name="SessionStart",cwd=str(self.home/".codex"))))

    def test_full_records_and_small_hook(self):
        text = "start" + "x"*800 + "end"
        for folder in [self.root/"personal",self.root/"domains/arts",self.folder]:
            (folder/"decision.md").write_text(text)
        (self.folder/"pending.md").write_text("not-ready")
        (self.folder/"brief.md").write_text("# Current\n- next step")
        msg = self.hook()
        self.assertIn("next step",msg)
        self.assertNotIn("xxxxx",msg)
        self.assertNotIn("not-ready",msg)
        full = self.runcli("localcore","context","demo")
        self.assertEqual(full.count(text),3)
        self.assertNotIn("not-ready",full)
        for folder in [self.root/"personal",self.root/"domains/arts",self.folder]:
            index = (folder/"INDEX.md").read_text()
            self.assertIn("decision.md",index)
            self.assertNotIn("pending",index)
        self.assertIn("projects/demo/INDEX.md",(self.root/"INDEX.md").read_text())
        (self.folder/"brief.md").write_text("- "+text)
        self.assertNotIn("progress",self.hook())

    def test_manual_index_and_custom_pages(self):
        path = self.folder/"INDEX.md"
        path.write_text("# Handmade")
        note = self.folder/"notes/构图.md"
        note.parent.mkdir()
        note.write_text("full composition")
        (note.parent/"linked.md").symlink_to(note)
        (note.parent/"pending.md").write_text("draft")
        self.hook()
        self.assertEqual(path.read_text(),"# Handmade")
        page = self.folder/"INDEX.localcore.md"
        self.assertIn("构图.md",page.read_text())
        self.assertNotIn("linked",page.read_text())
        self.assertNotIn("pending",page.read_text())
        self.assertIn(page.name,(self.root/"INDEX.md").read_text())
        info = json.loads(self.runcli("localcore","context","demo","--map"))
        self.assertEqual(info["index"],str(page))
        rev = self.runcli("localcore","versions")
        self.hook()
        self.assertEqual(rev,self.runcli("localcore","versions"))
        bundle = self.home/"notes.zip"
        self.runcli("localcore","bundle",str(bundle))
        self.runcli("localcore","restore",str(bundle))
        note.unlink()
        self.hook()
        self.assertNotIn("构图.md",page.read_text())
        self.runcli("localcore","adopt","demo",next((self.root/"imports").iterdir()).name)
        self.assertEqual(note.read_text(),"full composition")
