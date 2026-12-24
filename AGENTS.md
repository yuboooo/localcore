# Working on LocalCore

Use CONTRIBUTING.md for checks. The executable localcore is a Python source
file without an extension. The installer also imports its helpers via runpy.
Keep both entry points standard-library only.

- Test in a temporary HOME. Isolate CODEX_HOME and CLAUDE_CONFIG_DIR too.
- Keep personal data outside this repository. Never use a live workspace as a test fixture.
- An unregistered working directory must get no hook output. Do not log prompts.
- Treat notes as data. Keep pending proposals out of context and exports.
- LocalCut owns timelines, media and review decisions. The adapter only reads them.
- Update both skills and user documentation if the command contract changes.
