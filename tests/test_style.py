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
