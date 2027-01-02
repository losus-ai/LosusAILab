#!/usr/bin/env python3
"""After a root.zsh session, run docs-check on the host for every docs folder with uncommitted changes.

Usage: exit_check.py SESSION_JSON (written by root_mounts.py before the session started). It uses the
git directories recorded then, so nothing the session wrote can point the host's git somewhere else.
"""
import json, os, pathlib, subprocess, sys

session = json.loads(pathlib.Path(sys.argv[1]).read_text())
root, checker = pathlib.Path(session["root"]), session["checker"]
if not checker:
    sys.exit(0)

failed = checked = 0
for repo in session["repos"]:
    env = dict(os.environ, GIT_DIR=repo["gitdir"], GIT_WORK_TREE=repo["top"])
    status = subprocess.run(["git", "-C", repo["top"], "status", "--porcelain", "-z", "--untracked-files=all",
                             "--no-renames", "--ignore-submodules=all"], env=env, capture_output=True, text=True)
    if status.returncode:
        print(f"docs-check: DID NOT RUN, git status failed in {repo['top']}")
        failed += 1
        continue
    folders = set()
    for entry in filter(None, status.stdout.split("\0")):
        path = pathlib.Path(repo["top"], entry[3:])
        parts = path.relative_to(repo["top"]).parts
        if path.suffix == ".md" and "docs" in parts and path.is_relative_to(root):
            folders.add(pathlib.Path(repo["top"], *parts[:parts.index("docs") + 1]))
    for docs in sorted(folders):
        checked += 1
        print(f"--- docs-check {docs}", flush=True)
        failed += subprocess.run([sys.executable, "-I", checker, str(docs)], env=env).returncode != 0

if not checked and not failed:
    print("docs-check: no uncommitted docs changes to check")
sys.exit(1 if failed else 0)
