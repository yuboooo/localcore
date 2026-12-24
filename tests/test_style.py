import json
import test_loop


class Editing(test_loop.Fixture):
    def setUp(self):
        super().setUp()
        for project in ("a","b"):
            (self.home/project).mkdir()
            self.runcli("localcore","register",project,str(self.home/project))
            self.runcli("localcore","domain",project,"filmmaking")

    def style(self,key,title,*args):
        return self.runcli("localcore","style","a",key,title,"--level","explicit",
                           "--intent","keep line","--action","use insert",
                           "--limit","scene only","--source","shot 9",*args)

    def test_scope_update_export(self):
        self.style("titles","original")
        self.style("titles","updated")
        self.style("direction","shared","--scope","domain")
        self.assertEqual(self.style("titles","updated").strip(),"unchanged")
        self.assertNotIn("original",self.runcli("localcore","edit","a"))
        self.assertIn("updated",self.runcli("localcore","handoff","a","--to","claude"))
        self.assertNotIn("shared",self.runcli("localcore","export","a"))
        other=self.runcli("localcore","context","b")
        self.assertNotIn("updated",other)
        self.assertIn("shared",other)

    def test_playhead_and_selection_are_independent(self):
        state=self.home/"a/edit/work/app/context.json"
        state.parent.mkdir(parents=True)
        state.write_text('{"cut":"v1","selected_shot":3,"playhead":2.5}')
        report=self.runcli("localcore","edit","a")
        self.assertIn("选中 #3",report)
        self.assertIn("2.50s",report)
        self.assertNotIn("#None",report)
        state.write_text('{"cut":"v1","shot":{"number":2},"selected_shot":3}')
        report=self.runcli("localcore","edit","a")
        self.assertIn("播放头 #2",report)
        self.assertIn("选中 #3",report)
        snap=self.home/".local/share/localcore/projects/a/localcut.md"
        snap.write_text('invalid')
        self.assertIn("localcore sync a",self.runcli("localcore","edit","a"))
        import hashlib
        (self.home/"a/edit/cuts").mkdir()
        (self.home/"a/edit/cuts/v1.yaml").write_text("test")
        data=dict(cut="v1",shots=2,cut_sha256=hashlib.sha256(b"test").hexdigest())
        snap.write_text("```json\n"+json.dumps(data)+"\n```")
        self.assertNotIn("选中 #3",self.runcli("localcore","edit","a"))

    def test_live_signal_without_raw_prompt(self):
        for k in range(7):
            self.style("image--"+str(k),"sample"+str(k))
        self.style("dialogue--breakfast","cut-away")
        state=self.home/"a/edit/work/app/context.json"
        state.parent.mkdir(parents=True)
        state.write_text('{"cut":"v1","review_pending":true,"shot":{"number":9}}')
        sid="a"*32
        payload=json.dumps(dict(hook_event_name="UserPromptSubmit",session_id=sid,
                                cwd=str(self.home/"a"),prompt="保留对白 very-private"))
        result=json.loads(self.runcli("localcore","hook",stdin=payload))
        hint=result["hookSpecificOutput"]["additionalContext"]
        self.assertIn("localcore style",hint)
        self.assertIn('"review_pending": true',hint)
        self.assertNotIn("cut-away",hint)
        self.assertNotIn("sample0",hint)
        self.assertEqual(len(json.loads(self.runcli("localcore","context","a"))["editing"]["guidance"]),8)
        self.assertNotIn(sid,self.runcli("localcore","history","a"))
        # Legacy reminders are still reviewable without inspecting new prompts.
        inbox=self.home/".local/share/localcore/projects/a/.editorial-inbox.json"
        inbox.write_text(json.dumps({sid:dict(topics=["dialogue"])}))
        queue=self.runcli("localcore","history","a")
        self.assertIn("dialogue",queue)
        self.assertNotIn("very-private",queue+hint)
        self.assertNotIn(sid,self.runcli("localcore","history","a","--covered",sid))

    def test_live_preferences_are_not_cached(self):
        edit = self.home / "a/edit"
        edit.mkdir()
        (edit/"project.toml").touch()
        exe = self.home/".local/bin/localcut"
        exe.write_text("""#!/bin/sh
[ "$1" = taste ] && [ "$2" = active ] && [ "$3" = --edit-dir ] && [ "$4" = "$HOME/a/edit" ] || exit 1
cat "$HOME/answer"
""")
        exe.chmod(0o700)
        answer = self.home/"answer"
        item = dict(scope="project",text="Keep long pauses",context="Interviews",reason="hidden")
        answer.write_text(json.dumps(dict(items=[item,item,dict(item,status="pending",text="draft"),
                                                 dict(item,scope="global",text="Other films")])))
        out = self.runcli("localcore","edit","a")
        self.assertEqual(out.count(item["text"]),1)
        self.assertIn("Other films",out)
        self.assertNotIn("hidden",out)
        self.assertNotIn("draft",out)
        self.assertNotIn(item["text"],self.runcli("localcore","handoff","a","--to","codex"))
        answer.write_text('{"items":[]}')
        self.assertNotIn(item["text"],self.runcli("localcore","edit","a"))
        self.style("titles","still readable")
        answer.write_text("broken")
        self.assertIn("still readable",self.runcli("localcore","edit","a"))
