# LocalCore

A local Markdown workspace for Codex and Claude Code, with a read-only LocalCut adapter.
No daemon, model provider, database, or app required. Python 3.9+ on macOS or Linux.

## Install

Read the installer and hook command before installing. Run from this repository.

```sh
python3 install.py
~/.local/bin/localcore register film "/absolute/path/to/film"
~/.local/bin/localcore sync film
~/.local/bin/localcore context film
```

The installer copies the CLI and two skills, then merges SessionStart and UserPromptSubmit hooks into
the Codex hooks.json and Claude settings.json (respects CODEX_HOME and CLAUDE_CONFIG_DIR).
Existing unrelated entries are preserved. Restart clients. In Codex use /hooks to review the
LocalCore command. No trust settings are changed. Client policy and sandbox permissions still apply.
Rerun the installer after updating this repo. It refuses to overwrite edited managed files.
Use the same environment to uninstall with `python3 install.py --uninstall`. Notes and registry remain.

## Daily use

Register a dedicated project folder, never a broad directory. Open that folder or a child in either client.
For LocalCut, register the folder containing edit/ or edit/ itself. The deepest registered directory wins.
In a different working directory explicitly ask the agent to use `localcore context film`.
Use `localcore list` to see paths. This version pins project IDs to paths.
To move a project, close active sessions and update its absolute path in the private registry.json.

When trusted and enabled, both hooks supply bounded excerpts of active project notes as data.
They do not store prompts. The agent uses the skill to write source-attributed notes during work.
Writing decisions depends on agent behavior and permissions. A hook alone cannot infer intent.
Use the CLI for explicit writes. Pending notes remain private to manual review.
Review relevant lines directly in your Markdown editor to revise or remove them.

```sh
localcore note film observation "Wide view follows dialogue" --source "rough v2, clip 12"
localcore register trip "/absolute/path/to/trip"
localcore note trip experiment "Try a quiet wide view after dialogue" --source "film, rough v2"
localcore context trip
localcore export trip
```

After reviewing the next cut, add an outcome with evidence to trip. Use the migration skill to
discuss a cross-project change before making it a standing preference. No automatic promotion.
Export prints all active note categories to stdout. Review before sending to a phone or another tool.
Returning notes via localcore-migrate is a manual handoff. No phone or cloud syncing.

## Boundaries

- Private workspace under ~/.local/share/localcore/projects/ID. Keep it outside this repo.
  LocalCore sends no network requests. Context supplied to a client can reach its model provider.
- Hooks use only registered paths. Open unrelated tasks in separate directories. Memory is scoped by
  project, not encrypted or isolated from other processes running as your account.
- Sync calls ~/.local/bin/localcut status --brief and reads the active cut file. It replaces only
  generated localcut.md. Refresh before reviews. Hooks check active cut name and content against
  the snapshot. Notes are historical evidence and may refer to older cuts. Missing media or a stale
  snapshot needs review. No changes to a timeline, preference database or review acknowledgment.
- CLI writes use a local advisory lock and atomic replacement. Avoid concurrent manual file edits.
- To troubleshoot run `localcore context` in the actual client directory, check hook trust and
  try the installed hook with the event JSON below. Unregistered paths return no hook output.

```sh
python3 -c 'import json,os; print(json.dumps(dict(cwd=os.getcwd(),hook_event_name="SessionStart")))' | ~/.local/bin/localcore hook
python3 -m unittest discover -s tests -v
```
