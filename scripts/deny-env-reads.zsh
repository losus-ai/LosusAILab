#!/usr/bin/env zsh
# Guard env files from coding agents started on the host.
#   zsh scripts/deny-env-reads.zsh
# Claude Code (~/.claude/settings.json): deny reads of *.env anywhere under your home folder, and of
#   .env and .env.* in the folder you work in.
# OpenCode (~/.config/opencode/opencode.json): deny its read tool on *.env, and ask before every shell
#   command. These go last, where they win over earlier rules.
# Keeps every other setting, saves a backup of each file it changes, and can be run again safely.
set -e
python3 -I - <<'PY'
import json, os, pathlib, shutil, sys, time

home = pathlib.Path.home()
claude = home / ".claude/settings.json"
opencode = pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "opencode/opencode.json"

def add_claude(c):
    deny = c.setdefault("permissions", {}).setdefault("deny", [])
    deny += [r for r in ("Read(~/**/*.env)", "Read(./.env)", "Read(./.env.*)") if r not in deny]

def add_opencode(c):
    ours = [{"action": "shell", "resource": "*", "effect": "ask"},
            {"action": "read", "resource": "*.env", "effect": "deny"}]
    c.setdefault("$schema", "https://opencode.ai/config.json")
    c["permissions"] = [r for r in c.get("permissions", []) if r not in ours] + ours  # last match wins

failed = False
for path, add in ((claude, add_claude), (opencode, add_opencode)):
    try:
        old = path.read_text() if path.exists() else ""
        config = json.loads(old) if old.strip() else {}
        before = json.dumps(config)
        add(config)
        if json.dumps(config) == before:
            print(f"{path}: already there")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            backup = path.with_name(f"{path.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
            shutil.copy2(path, backup)
            print("backup:", backup)
        path.write_text(json.dumps(config, indent=2) + "\n")
        print(f"{path}: updated")
    except (ValueError, TypeError, AttributeError) as e:
        print(f"{path}: NOT changed, could not read it as the expected JSON ({e})")
        failed = True
sys.exit(failed)
PY
