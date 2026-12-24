# LocalCore

[![CI](https://github.com/yuboooo/localcore/actions/workflows/ci.yml/badge.svg)](https://github.com/yuboooo/localcore/actions/workflows/ci.yml)
[![License: GPLv3](https://img.shields.io/badge/license-GPLv3-blue.svg)](LICENSE)

**Share indexed Markdown memory across Codex and Claude Code.**
Register a directory once. When you start a session there, LocalCore gives
the agent a project index and a short progress hint when available. Switch clients and the same notes follow.
Hooks stay silent outside registered directories. For new Codex chats,
[optional chat continuity](INSTALL.md#optional-codex-chat-continuity) asks the
agent to look up explicitly resumed projects and check for durable changes.
A small *✓ LocalCore · Film* footer indicates verified saves in a reply.
Reads and duplicate notes stay quiet.

For example, an editor can record a decision in Codex and revisit it in
Claude Code. A separate, optional [LocalCut](https://github.com/yuboooo/localcut)
adapter reads the current cut and review summary without changing the timeline.

Runs on macOS and Linux with Python 3.9+ and the standard library. No daemon,
account or model API is required by LocalCore.

## Continuity and backup

[First use, transfer and restore](PORTABILITY.md) documents scope and exclusions.
Run `localcore status` for a receipt and `localcore view` for an offline HTML
snapshot. Browse scopes and projects in the sidebar, filter the list with
Command-K or Ctrl-K and move between records with the arrow keys. The info
button opens project details. Select the snapshot date for backup counts.
Light and dark appearances follow the system. Re-run the command to refresh.
Registered projects share only selected personal and domain context.
Local versions and portable archives are private, unencrypted files.

## Quick start

Review [the installation instructions](INSTALL.md) and [privacy notes](SECURITY.md)
before enabling hooks. Use a disposable example directory for the first run.

```sh
git clone https://github.com/yuboooo/localcore.git
cd localcore
python3 install.py
export PATH="$HOME/.local/bin:$PATH"
demo="$(mktemp -d)"
localcore register demo "$demo"
localcore note demo decision "Keep the opening quiet" --source "Editing review"
cd "$demo"
localcore context
```

Look for the project ID `demo` and the decision in the JSON response.
Start a new trusted client session in the same directory and ask which
opening the project calls for. The CLI reads notes deterministically.
Automatic note taking depends on the agent following its skill.

## How it works

| Component | Responsibility |
| --- | --- |
| CLI | Directory registration, Markdown updates, context and export |
| Hooks | Scoped context at session start and prompt submission |
| [LocalCore skill](skills/localcore/SKILL.md) | Guidance for project decisions and reviews |
| [Migration skill](skills/localcore-migrate/SKILL.md) | User-directed selection and import of previous work |
| Optional LocalCut adapter | Read-only snapshots and detection of changed cuts |

## Daily use

Register a dedicated project folder, never a broad directory. Open that folder or a child in either client.
For LocalCut, register the folder containing edit/ or edit/ itself. The deepest registered directory wins.
In a different working directory explicitly ask the agent to use `localcore context film`.
Use `localcore list` to see paths. This version pins project IDs to paths.
To move a project, close active sessions and update its absolute path in the private registry.json.

Both hooks supply paths to generated Markdown indexes and, when available, one
complete short progress entry and current cut, shot and review status. They do
not classify prompts or select matching notes. Agents choose what to search and
read, including relevant decisions in other projects when in scope.
Use `localcore context film --map` for just the entry points. Explicit
`localcore context film` returns full standard notes and all applicable style
rows. Read additional topic pages through the index.
Hooks also snapshot eligible native documents and do not store prompts. The agent uses the skill to write source-attributed notes during work.
Writing decisions depends on agent behavior and permissions. A hook alone cannot infer intent.
Use the CLI or edit ordinary Markdown directly, then run `localcore backup`. Pending notes remain private to manual review.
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

## LocalCut connection

Register the specific footage folder or its edit directory. LocalCut builds with
index discovery can include the matching project ID and map command in their
agent brief. Run `localcore edit ID` for local guidance alongside confirmed
preferences read live from `~/.local/bin/localcut taste active`. LocalCut owns
approval, correction and deletion. No preference text is written to snapshots,
notes or exports by this lookup. Without the CLI, local guidance still works.

`localcore edit ID` distinguishes the saved playhead from the selected shot.
When they disagree, check the source range and the user's reference before editing.
Refresh a stale snapshot with `localcore sync ID`. A missing playhead shot remains
unknown. Sync cannot update the app's saved playhead or confirm a preference.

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
```

## Development

See [Contributing](CONTRIBUTING.md) for the isolated test suite and [AGENTS.md](AGENTS.md)
for repository conventions. LocalCore is licensed under [GPLv3](LICENSE).
