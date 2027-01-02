#!/usr/bin/env python3
"""Write the compose override, config and rules that root.zsh runs OpenCode with.

Usage: root_mounts.py ROOT OUTDIR. Secret-named files under ROOT are covered with /dev/null
and secret-named folders with an empty tmpfs. It goes by name only: a secret pasted into an
ordinary file stays readable.
"""
import fnmatch, json, os, pathlib, re, sys

FILES = [".env", ".env.*", "*.env", "client_secret*.json", "*credentials*.json", "*credentials*.md",
         "token.json", "tokens.json", "*-token.json", "*_token.json", "*secret*.txt", "*secret*.json",
         "*secret*.yaml", "*secret*.yml", "*.pem", "*.key", "*.p12", "*.pfx", "*.tfstate*", "id_rsa*",
         "id_ed25519*", "kaggle.json", ".netrc", ".npmrc", ".pypirc", ".pgpass"]
DIRS = [".git", ".ssh", "secrets", "tokens"]

root = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2])
if not root.is_dir():
    sys.exit(f"not a folder: {root}")

def secret(name):
    return any(fnmatch.fnmatchcase(name.lower(), p) for p in FILES)

files, dirs = set(), set()
for here, subdirs, names in os.walk(root):
    for d in list(subdirs):
        path = os.path.join(here, d)
        if d.lower() in DIRS and not os.path.islink(path):
            dirs.add(path)
            subdirs.remove(d)
    for n in names + [d for d in subdirs if os.path.islink(os.path.join(here, d))]:
        if not secret(n):
            continue
        # a secret-named link hides what it points to, when that is inside the root
        real = pathlib.Path(here, n).resolve()
        if real.is_relative_to(root) and real.is_file():
            files.add(str(real))
        elif real.is_relative_to(root) and real.is_dir():
            dirs.add(str(real))

inside = lambda p: "/workspace/" + os.path.relpath(p, root)
esc = lambda s: s.replace("$", "$$")  # compose would expand $
volumes = [{"type": "bind", "source": "/dev/null", "target": esc(inside(f)), "read_only": True}
           for f in sorted(files)]
volumes += [{"type": "tmpfs", "target": esc(inside(d))} for d in sorted(dirs)]

rules = out / "rules"
rules.mkdir(parents=True, exist_ok=True)
home = pathlib.Path.home()
top = home / ".claude/CLAUDE.md"
if top.exists():
    text = top.read_text()
    (rules / "00-global.md").write_text(re.sub(r"^@.*\n", "", text, flags=re.M))
    for i, ref in enumerate(re.findall(r"^@~/(\S+)", text, re.M), 1):
        if (home / ref).is_file():
            (rules / f"{i:02d}-{pathlib.Path(ref).name}").write_text((home / ref).read_text())

config = json.loads(pathlib.Path("opencode/opencode.json").read_text())
config["instructions"] = ["/home/node/rules/*.md"]
config["permissions"] = [{"action": a, "resource": "*", "effect": e} for a, e in  # last match wins
                         [("shell", "ask"), ("edit", "ask"), ("webfetch", "deny"), ("websearch", "deny")]]
(out / "opencode.json").write_text(json.dumps(config, indent=2))
(out / "masked.txt").write_text("".join(inside(p) + "\n" for p in sorted(files | dirs)))

volumes += [
    {"type": "bind", "source": esc(str((out / name).resolve())), "target": target, "read_only": True}
    for name, target in [("rules", "/home/node/rules"), ("masked.txt", "/home/node/masked.txt"),
                         ("opencode.json", "/home/node/.config/opencode/opencode.json")]
]
(out / "override.json").write_text(json.dumps({"services": {"opencode": {"volumes": volumes}}}))
print(f"Hiding {len(files)} files and {len(dirs)} folders under {root}")
