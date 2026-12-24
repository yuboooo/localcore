"""Optional integration with a LocalCut checkout and its development interpreter."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import unittest

import test_loop


@unittest.skipUnless(os.environ.get("LOCALCUT_TEST_SOURCE"), "set LOCALCUT_TEST_SOURCE to run both CLIs")
class Bridge(test_loop.Fixture):
    def test_live_round_trip(self):
        src = Path(os.environ["LOCALCUT_TEST_SOURCE"]).resolve() / "src"
        self.env["PYTHONPATH"] = str(src)
        exe = self.home / ".local/bin/localcut"
        exe.write_text("#!/bin/sh\nexec " + shlex.quote(sys.executable) + ' -B -m localcut.cli "$@"\n')
        exe.chmod(0o700)
        batch = subprocess.run([sys.executable, "-B", "-c", """
from pathlib import Path
from localcut import feedback
from localcut.layout import Layout
layout = Layout(Path.home()/"film/edit")
layout.ensure()
layout.project_toml.write_text('[project]\\nvideos_dir = ".."')
layout.cut_file().write_text("segments: []")
feedback.record(layout,"main",[],[{"src":"clip","in":0,"out":3}])
print(feedback.recent(layout,"main")[0]["batch"])
"""], env=self.env, text=True, stdout=subprocess.PIPE, check=True).stdout.strip()
        film = self.home/"film"
        def cut(*args, data=None):
            raw = subprocess.check_output([exe,*args,"--edit-dir",film/"edit"],env=self.env,
                                          input=json.dumps(data),text=True)
            return json.loads(raw[raw.index("{"):])
        def live():
            return self.runcli("localcore","edit","movie")
        self.runcli("localcore","register","movie",str(film))
        self.runcli("localcore","note","movie","decision","Opening decision","--source","review")
        proposal = dict(text="Hold pauses",context="Interviews",reason="Example",batches=[batch])
        item, = cut("taste","propose",data=proposal)["items"]
        self.assertNotIn("Hold pauses",live())
        cut("taste","confirm","--yes",data=dict(id=item["id"],revision=1))
        self.assertEqual(live().count("Hold pauses"),1)
        self.runcli("localcore","sync","movie")
        snap = self.home/".local/share/localcore/projects/movie/localcut.md"
        self.assertNotIn("Hold pauses",snap.read_text())
        status = cut("status","--brief")
        self.assertNotIn("Opening decision",str(status))
        self.assertEqual(status["localcore"]["project"],"movie")
        cut("taste","edit","--yes",data=dict(id=item["id"],revision=2,text="Keep replies"))
        self.assertIn("Keep replies",live())
        self.assertNotIn("Hold pauses",live())
        cut("taste","forget","--yes",data=dict(id=item["id"],revision=3))
        self.assertNotIn("Keep replies",live())
