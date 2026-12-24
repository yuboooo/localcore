"""Install or remove only LocalCore-owned entries. User notes survive uninstall."""
import hashlib, json, os, runpy, shlex, sys
from pathlib import Path

src = Path(__file__).resolve().parent
lc = runpy.run_path(str(src / "localcore"))
home, root = lc["HOME"], lc["ROOT"]
load, dump, write, read = (lc[k] for k in ("load","dump","write","read"))
cli = home / ".local/bin/localcore"
manifest = root / "install.json"
agents = [(Path(os.environ.get("CODEX_HOME", home / ".codex")), "hooks.json"),
          (Path(os.environ.get("CLAUDE_CONFIG_DIR", home / ".claude")), "settings.json")]
cmd = shlex.join([sys.executable, str(cli), "hook"])
files = {cli:src/"localcore", root/"view.html":src/"view.html"}
for base, _ in agents:
    for skill in (src / "skills").glob("*/SKILL.md"):
        files[base / "skills" / skill.parent.name / "SKILL.md"] = skill


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def install(remove):
    previous = load(manifest)
    if remove and not previous:
        return
    configs = {}
    for dst in files:
        if dst.is_symlink() or dst.parent.is_symlink():
            sys.exit("Refusing linked destination: " + str(dst))
        if dst.exists() and digest(read(dst)) != previous.get("files",{}).get(str(dst)):
            sys.exit("Refusing to overwrite unmanaged or edited file: " + str(dst))
    for base, filename in agents:
        path = base / filename
        if path.is_symlink():
            sys.exit("Refusing linked config: " + str(path))
        cfg = load(path)
        hooks = cfg.setdefault("hooks",{})
        for event in lc["EVENTS"]:
            entries = hooks.setdefault(event,[])
            if not isinstance(entries,list):
                sys.exit("Unexpected settings: " + str(path))
            old = previous.get("entry")
            if old and old in entries:
                entries.remove(old)
            entry = {"hooks":[{"type":"command","command":cmd,"timeout":5}]}
            if not remove:
                if entry in entries:
                    sys.exit("Unmanaged duplicate hook")
                entries.append(entry)
            if not entries:
                del hooks[event]
        if not hooks:
            del cfg["hooks"]
        configs[path] = cfg
    if not remove:
        lc["initialize"]()
        record = {"entry":entry, "files":{str(d):digest(read(s)) for d,s in files.items()}}
        dump(manifest,record)
        for dst, source in files.items():
            write(dst,read(source))
        cli.chmod(0o700)
    for path,cfg in configs.items():
        if cfg != load(path):
            dump(path,cfg)
    if remove:
        for dst in files:
            dst.unlink(missing_ok=True)
            if dst != cli and dst.parent.exists() and not any(dst.parent.iterdir()):
                dst.parent.rmdir()
        manifest.unlink()
    if not remove:
        lc["inventory"]()
        lc["snapshot"]()
        lc["status"]()
    print("Removed integrations, kept notes" if remove else "Installed. Review hook trust in each client.")


if sys.argv[1:] not in ([], ["--uninstall"]):
    sys.exit("Usage: python3 install.py [--uninstall]")
with lc["locked"]():
    install(bool(sys.argv[1:]))
