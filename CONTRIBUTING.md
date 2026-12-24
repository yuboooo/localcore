# Contributing to LocalCore

Start with a small reproducible example. Describe the user-visible problem and
include the expected behavior. Discuss changes to the workspace layout, automatic
context or permissions before implementing a large migration.

## Local checks

Use Python 3.9 or newer on macOS or Linux. Tests create temporary homes, install
both integrations there and run without accounts, real media or network access.

```sh
python3 -m py_compile localcore install.py
python3 -m unittest discover -s tests -v
git diff --check
```

Use synthetic fixtures. Never attach private Markdown, registry paths, client
settings, hook payloads or media. Add regression coverage for the behavior you
change. Keep unrelated hooks intact and test both installation and removal.

Submit a focused pull request with the reason for the change, checks performed
and any migration or permission implications. Contributions use the project's
[GPLv3 license](LICENSE).

For a cross-repository smoke test, set `LOCALCUT_TEST_SOURCE` to an absolute
LocalCut checkout path and run the isolated suite with its development Python.
The bridge test uses a disposable home, a synthetic edit and both source CLIs.
It covers the preference lifecycle without network access or real footage.
