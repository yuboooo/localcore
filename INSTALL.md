# Installation and removal

Use a stable Python 3.9+ interpreter on macOS or Linux. Hooks record its absolute
path. Reinstall if you move the interpreter. Run from the repository root.

## Before installing

Read [backup scope and privacy limits](PORTABILITY.md). Installation inventories
session files and saves a first local snapshot. Enabled hooks also check for
changed native Markdown outside registered folders. Uninstall preserves the
archive, imported bundles, notes and generated HTML.

Read install.py and localcore. Installation changes both clients even if only
one is installed. Keep a private backup of any existing client settings.
Close settings editors while installing. Use the same account and environment
for installation, updates and removal. Do not use sudo.

| Location | Change |
| --- | --- |
| ~/.local/bin/localcore | Executable copy |
| ~/.local/share/localcore | Install manifest, registry and private notes |
| ~/.codex/hooks.json | Codex session and prompt hooks |
| ~/.claude/settings.json | Claude Code session and prompt hooks |
| Both client directories under skills/ | localcore and localcore-migrate |

CODEX_HOME and CLAUDE_CONFIG_DIR override the client directories. Settings
must be valid JSON. The installer preserves unrelated keys but may reformat
the files. It refuses to overwrite modified or unmanaged skill files.

## Install or update

```sh
python3 install.py
export PATH="$HOME/.local/bin:$PATH"
localcore list
```

After reviewing new source, rerun the installer to update the copies. Restart
clients and review the LocalCore hook in Codex with /hooks. Trust only a command
you have inspected. Client policies or sandbox permissions may prevent writes.

## Optional LocalCut integration

Install LocalCut separately. Its executable must be at ~/.local/bin/localcut.
Register an existing project root or its edit directory. Replace the example
path with your own.

```sh
localcore register film "/absolute/path/to/film"
localcore sync film
localcore context film
```

Sync refreshes a generated summary. It does not continuously watch the project.

## Remove

```sh
python3 install.py --uninstall
```

This removes managed files and hook entries while keeping the private workspace.
If the installer reports edited files, review and back up your changes before
reconciling them. Never commit the backup.

## Optional Codex chat continuity

Run `python3 install.py --codex-chat` to add the guidance in chat.md to
`$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`). This applies across
Codex chats. Start a new chat after installing. Plain updates keep this choice.
Use `python3 install.py --no-codex-chat` to remove the block. Uninstall also
removes it. Keep custom instructions outside the marked block. The installer
stops if the managed text has changed.

An explicit project resumption can prompt the agent to look up that project
outside its folder. Hooks still emit nothing for unregistered directories.
No prompts are stored by this feature. The agent decides what to save and
renders the receipt in Markdown. Client permissions still apply.
