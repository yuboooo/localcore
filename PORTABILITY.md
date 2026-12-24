# First use, continuity and recovery

## What runs automatically

Install with a trusted Python interpreter as described in INSTALL.md. Installation
creates the workspace, counts local session files, snapshots eligible Markdown and
prints a receipt. Running `localcore init` again is safe. No new version is created
for unchanged content.

SessionStart and UserPromptSubmit hooks check for changes to supported files, even
when no project matches. Only registered directories receive context. SessionStart
also inventories available session files. Run `localcore history ID` to see up
to three outstanding Codex session IDs for a matching project. The CLI reads only the first metadata line to
identify a session, never imports prompts, and records no raw conversation. The
native agent can read relevant conversations with its own authorized tools, summarize
them and advance the queue. History access, model judgment and sandbox write access
vary by client. The skill cannot force a model to make a durable note.

## Navigate and edit

The workspace, personal, domain and project directories have generated INDEX.md
maps. Existing manual maps are preserved: LocalCore uses INDEX.localcore.md as
a fallback, or points to the directory if both names belong to you. The global
map lists registered names, without the contents of their notes. Hooks include
only the last brief bullet if it fits intact in 240 characters. Keep each update
on one line. Use the map to read longer updates and follow source references.

Edit existing standard pages or add notes/<topic>.md directly inside a project,
personal or domain folder. Use 1–100 letters, numbers, underscores or hyphens
for the topic, excluding pending and index. Pages are included in the private
backup and bundle; project adoption adds missing pages. Standard text handoff,
export and dashboard summaries do not inline custom pages. Review them separately.
Maps regenerate on snapshots (including hooks and backup) and are not archived.
Run `localcore backup` before switching clients if edits happened outside the CLI.

## What is saved

- LocalCore Markdown, project progress checkpoints, domain mapping and read-only
  LocalCut summaries. Pending records and local path mappings are excluded from bundles.
- Nonempty user AGENTS.md or CLAUDE.md, user skills' SKILL.md, eligible top-level
  Codex memory Markdown (excluding raw_memories.md) and Claude memory Markdown for
  exact enrolled directory slugs. No credentials database, full client settings,
  executable skill resources or media.
- Linked skills are skipped by default. After checking the destination, pin a
  specific user-owned linked skill with `localcore pin-skill codex NAME` or
  `localcore pin-skill claude NAME`. Changing the link target invalidates the pin.
- Empty files, files over 512 KiB, inaccessible text and likely tokens are excluded.
  Pattern checks cannot detect every secret. Treat all files and exports as private.

The local archive stores versions by content digest. LocalCore writes create a
snapshot immediately. Changes made by other apps are picked up at the next hook
or backup. There is no always-on daemon. Manual deletions do not erase old versions.
The version archive, ZIP and HTML are unencrypted. A second copy on separate,
protected storage is needed for disk failure.

## Inspect, resume and correct

```sh
localcore status
localcore view                 # private, searchable browser snapshot
localcore history film         # metadata only
localcore domain film filmmaking
localcore note film decision "Keep room tone" --source "review 4"
localcore note film decision "Shorten room tone" --replace "Keep room tone" --source "review 5"
localcore verify
localcore versions
```

Use --scope personal or --scope domain only for explicit shared guidance.
The default is project. Personal guidance reaches every registered project.
Review notes before sharing. Export prints project notes only. Handoff also
includes personal and linked domain notes. Both are plain Markdown.

## Change clients

On the same computer, use the official client with the installed skills in the
same project folder. Ask it to resume from LocalCore. No copy is required.
`localcore handoff film --to claude` prints the brief to verify what is available.
Use `localcore export film` for a smaller manual handoff on a phone. This is
not automatic cloud synchronization.

## Change computers

```sh
# Source machine, in a private directory outside version control
localcore backup
localcore bundle private.zip
# Optional: localcore bundle previous.zip --revision REVISION

# Destination machine, after installing LocalCore and transferring the ZIP
localcore restore private.zip
localcore register film /absolute/path/to/local/film
localcore adopt film BATCH
localcore context film
```

Restore validates internal checksums and stages the bundle under imports/BATCH.
Checksums detect damage but do not prove who created the file. Use trusted archives.
Adopt fills missing categories in a same-ID project. It leaves existing categories
and agent instructions untouched. Use the migration skill to reconcile existing
notes or adapt staged personal, domain and skill documents. Do not import previous
permissions. A project registration is local to each machine.

## Editing direction

LocalCut projects and projects linked with `localcore domain ID filmmaking`
get a separate editing brief. `localcore edit ID` lists the current shot when
available, the intended result, a possible edit, where it applies and its source.
Use the same key to update a decision. Scope defaults to this project.

```sh
localcore style film dialogue--arrival "Keep the exchange" \
  --level explicit --intent "Preserve the timing of the reply" \
  --action "Try a cutaway over the first line" --limit "Arrival scene only" \
  --source "Rough cut review, shot 8"
```

Use --level trial for an interpretation or an untested preference. Only use
--scope domain for guidance that should be available in other filmmaking
projects. An explicit intention is not an approval of the proposed edit.
Project export includes only project direction. Handoff includes shared direction.

Hooks do not parse prompt text or save new topic reminders. Previously saved
pointers remain available via history. Review depends on the client exposing
the original conversation. A pointer cannot establish a preference. LocalCore
never approves or changes a LocalCut timeline.
