#!/usr/bin/env zsh
# Add Claude Code Read deny rules for env files to ~/.claude/settings.json.
#   zsh scripts/deny-env-reads.zsh
# Covers *.env anywhere under your home folder, and .env and .env.* in the folder you work in.
# Keeps every other setting, saves a backup, and changes nothing if the rules are there.
set -e
python3 -I - <<'PY'
import json, pathlib, shutil, sys, time

path = pathlib.Path.home() / ".claude/settings.json"
old = path.read_text() if path.exists() else ""
settings = json.loads(old) if old.strip() else {}  # stops here, changing nothing, if it is not valid JSON
deny = settings.setdefault("permissions", {}).setdefault("deny", [])
new = [r for r in ("Read(~/**/*.env)", "Read(./.env)", "Read(./.env.*)") if r not in deny]
if not new:
    sys.exit(print("already there; nothing changed"))
deny += new
path.parent.mkdir(exist_ok=True)
if path.exists():
    backup = path.with_name(f"settings.json.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    shutil.copy2(path, backup)
    print("backup:", backup)
path.write_text(json.dumps(settings, indent=2) + "\n")
print("added:", *new, sep="\n  ")
PY
