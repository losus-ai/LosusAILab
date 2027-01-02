#!/usr/bin/env python3
"""Write the compose override, config and rules that root.zsh runs OpenCode with.

Usage: root_mounts.py ROOT OUTDIR [MOUNT_AT]. Secret-named files under ROOT are covered with /dev/null
and secret-named folders with an empty tmpfs. It goes by name only: a secret pasted into an
ordinary file stays readable.
"""
import fnmatch, json, os, pathlib, re, subprocess, sys, tempfile

FILES = [".env", ".env.*", "*.env", "client_secret*.json", "*credentials*.json", "*credentials*.md",
         "token.json", "tokens.json", "*-token.json", "*_token.json", "*secret*.txt", "*secret*.json",
         "*secret*.yaml", "*secret*.yml", "*.pem", "*.key", "*.p12", "*.pfx", "*.tfstate*", "id_rsa*",
         "id_ed25519*", "kaggle.json", ".netrc", ".npmrc", ".pypirc", ".pgpass"]
DIRS = [".git", ".ssh", "secrets", "tokens"]

root = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2])
if not root.is_dir():
    sys.exit(f"not a folder: {root}")
home_dir = pathlib.Path.home().resolve()
if (home_dir.is_relative_to(root)  # /, /home or your home folder
        or (root.is_relative_to(home_dir) and root.relative_to(home_dir).parts[0].startswith("."))
        or {part.lower() for part in root.parts} & set(DIRS)):
    sys.exit(f"refusing to open {root}: it is or holds private files. Start in a project folder.")

def secret(name):
    return any(fnmatch.fnmatchcase(name.lower(), p) for p in FILES)

files, dirs = set(), set()
for here, subdirs, names in os.walk(root):
    for d in list(subdirs):
        path = os.path.join(here, d)
        if d.lower() in DIRS and not os.path.islink(path):
            dirs.add(path)
            subdirs.remove(d)
    if ".git" in names:  # a submodule or worktree pointer: the host's git follows it, so hide it too
        files.add(os.path.join(here, ".git"))
    for n in names + [d for d in subdirs if os.path.islink(os.path.join(here, d))]:
        if not secret(n):
            continue
        # a secret-named link hides what it points to, when that is inside the root
        real = pathlib.Path(here, n).resolve()
        if real.is_relative_to(root) and real.is_file():
            files.add(str(real))
        elif real.is_relative_to(root) and real.is_dir():
            dirs.add(str(real))

at = sys.argv[3] if len(sys.argv) > 3 else "/workspace"  # where ROOT appears in the container
inside = lambda p: at + "/" + os.path.relpath(p, root)
esc = lambda s: s.replace("$", "$$")  # compose would expand $
volumes = [{"type": "bind", "source": "/dev/null", "target": esc(inside(f)), "read_only": True}
           for f in sorted(files)]
volumes += [{"type": "tmpfs", "target": esc(inside(d))} for d in sorted(dirs)]

rules = out / "rules"
rules.mkdir(parents=True, exist_ok=True)
for old in rules.glob("*.md"):  # this script's own copies from an earlier start
    old.unlink()
# tickets, email and messages: nothing here uses them, and they crowd a small model
SKIP = re.compile(r"bug-bash|jira|email|dm-pbcopy")
home = pathlib.Path.home()
top = home / ".claude/CLAUDE.md"
if top.exists():
    text = top.read_text()
    (rules / "00-global.md").write_text(re.sub(r"^@.*\n", "", text, flags=re.M))
    for i, ref in enumerate(re.findall(r"^@~/(\S+)", text, re.M), 1):
        if (home / ref).is_file() and not SKIP.search(ref):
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
# Claude Code plugin skills that work in this container, and the /docs-check and /plan-bash commands. The installed
# plugin wins; a checkout of the plugin repo (CLAUDE_PLUGINS) covers what is not installed.
cache = home / ".claude/plugins/cache/losus-ai"
repo = pathlib.Path(os.environ.get("CLAUDE_PLUGINS", home / "LosusAI/Projects/Claude/claude-code-plugins"))

def find(plugin, path, repo_path):
    installed = sorted(cache.glob(f"{plugin}/*/{path}"),
                       key=lambda p: [int(n) for n in re.findall(r"\d+", str(p.relative_to(cache)))])
    if installed:
        return installed[-1]
    return repo / repo_path if (repo / repo_path).exists() else None

extras = [("/home/node/.claude/skills/" + name, find(name, "skills/" + name, f"{name}/plugins/{name}/skills/{name}"))
          for name in ("plan-bash",)]
extras.append(("/home/node/.claude/skills/planning-docs", find("planning-docs", "skills/planning-docs",
                                                              "docs/skill/planning-docs")))
checker = find("docs-hub", "scripts/docs_check.py", "docs-hub/plugins/docs-hub/scripts/docs_check.py")
if checker:
    extras.append(("/home/node/docs-check", checker.parent))
extras.append(("/home/node/plan-bash", pathlib.Path("opencode/plan-bash")))
extras.append(("/home/node/.config/opencode/commands", pathlib.Path("opencode/commands")))
volumes += [{"type": "bind", "source": esc(str(src.resolve())), "target": target, "read_only": True}
            for target, src in extras if src]
print("Added: " + ", ".join(target.rsplit("/", 1)[1] for target, src in extras if src))

# The docs as last committed, for checks that need "before": the container gets this copy, never .git.
def git(at, *args, data=None):
    r = subprocess.run(["git", "-C", str(at), *args], input=data, capture_output=True)
    return r.stdout if r.returncode == 0 else None

run = pathlib.Path(tempfile.mkdtemp(prefix="run-", dir=out))
copies = run / "baseline"
copies.mkdir()
repos = []
candidates = {root} | {pathlib.Path(p).parent for p in files | dirs if os.path.basename(p) == ".git"}
for candidate in sorted(candidates):
    found = git(candidate, "rev-parse", "--show-toplevel", "--absolute-git-dir")
    if not found:
        continue
    top, gitdir = found.decode().splitlines()
    if any(r["top"] == top for r in repos):
        continue
    repos.append({"top": top, "gitdir": gitdir})
    listing = git(top, "ls-tree", "-r", "-z", "--name-only", "HEAD") or b""
    wanted = []
    for name in listing.decode(errors="replace").split("\0"):
        path = pathlib.Path(top, name)
        if (name.endswith(".md") and "docs" in pathlib.Path(name).parts and path.is_relative_to(root)
                and not secret(path.name) and not any(part.lower() in DIRS for part in path.relative_to(root).parts)):
            wanted.append((name, path.relative_to(root)))
    blobs = git(top, "cat-file", "--batch", data="".join(f"HEAD:{n}\n" for n, _ in wanted).encode()) or b""
    at = 0
    for _, rel in wanted:
        end = blobs.index(b"\n", at)
        size = int(blobs[at:end].split()[-1])
        target = copies / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blobs[end + 1:end + 1 + size])
        at = end + 2 + size
(run / "session.json").write_text(json.dumps({"root": str(root), "checker": str(checker) if checker else None, "repos": repos}))
(out / "last-run").write_text(str(run))
volumes.append({"type": "bind", "source": esc(str(copies.resolve())), "target": "/home/node/baseline", "read_only": True})
environment = {"DOCS_CHECK_BASELINE": "/home/node/baseline", "DOCS_CHECK_WORKSPACE": at}

(out / "override.json").write_text(json.dumps({"services": {"opencode": {"volumes": volumes, "environment": environment}}}))
print(f"Hiding {len(files)} files and {len(dirs)} folders under {root}")
