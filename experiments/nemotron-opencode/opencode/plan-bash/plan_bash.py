#!/usr/bin/env python3
"""Read-only first step of plan-bash for /plan-bash: find the plan and say where it stands.

Usage: plan_bash.py [NUMBER] [PROJECT_FOLDER]. It changes nothing.
"""
import pathlib, re, sys

def say(line=""):
    print(line)

def stop(verdict, *lines):
    say(f"plan-bash: {verdict}")
    for line in lines:
        say(line)
    sys.exit()

def plans_in(folder):
    return sorted(p for p in folder.glob("*.md") if re.match(r"\d{4,5}-", p.name))

def tasks(text):
    """(open, done) task lines; struck-through (obsolete, dropped, deferred) ones are left out."""
    found = re.findall(r"^\s*- \[([ xX])\] +(?!~~)(.+)$", text, re.M)
    return [t for mark, t in found if mark == " "], [t for mark, t in found if mark != " "]

def status(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    s = m and re.search(r"^status: *(.+)$", m.group(1), re.M)
    return s.group(1).strip() if s else "none"

def listing(root):
    rows = []
    for p in plans_in(root / "docs/plans"):
        o, d = tasks(p.read_text(errors="replace"))
        rows.append(f"  {p.name}  status: {status(p.read_text(errors='replace'))}  open {len(o)} of {len(o) + len(d)}")
    rows += [f"  {p.name}  (archived)" for p in plans_in(root / "docs/plans/archive")]
    return rows or ["  no numbered plans"]

args = sys.argv[1:]
number = args[0] if args else ""
start = pathlib.Path(args[1] if len(args) > 1 else ".").resolve()
if number and not re.fullmatch(r"\d{1,5}", number):
    stop("DID NOT RUN", f"'{number}' is not a plan number. Use: /plan-bash 7 [project folder]")
root = next((p for p in (start, *start.parents) if (p / "docs/plans").is_dir()), None)
if root is None:
    below = sorted({d.parents[1] for pattern in ("*/docs/plans", "*/*/docs/plans") for d in start.glob(pattern)})
    stop("DID NOT RUN", f"No docs/plans at or above {start}. Plans are numbered per project, so name one:",
         *[f"  /plan-bash {number or '<number>'} {p.relative_to(start)}" for p in below])
say(f"Project: {root}")
if not number:
    stop("NO NUMBER GIVEN", "Ask which plan. The plans are:", *listing(root))

number = number if len(number) == 5 else number.zfill(4)
active = list((root / "docs/plans").glob(f"{number}-*.md"))
archived = list((root / "docs/plans/archive").glob(f"{number}-*.md"))
rel = lambda p: p.relative_to(root)
if len(active) + len(archived) > 1:
    stop("DUPLICATE NUMBER", "Report these and stop:", *[f"  {rel(p)}" for p in active + archived])
if archived:
    stop("ALREADY ARCHIVED", f"Plan {number} is {rel(archived[0])}. There is nothing to do.")
if not active:
    stop("NOT FOUND", f"There is no plan {number}. Ask which one was meant. The plans are:", *listing(root))

text = active[0].read_text(errors="replace")
todo_file = root / "docs/plans/TODO.md"
todo = todo_file.read_text(errors="replace") if todo_file.exists() else ""
section = re.search(rf"^## {number} .*?$(.*?)(?=^## |\Z)", todo, re.M | re.S)
open_, done = tasks(text)
say(f"Plan: {rel(active[0])}  status: {status(text)}")
say(f"Plan file: {len(open_)} open, {len(done)} done")
if section:
    o, d = tasks(section.group(1))
    same = (len(o), len(d)) == (len(open_), len(done))
    say(f"TODO.md section: {len(o)} open, {len(d)} done" + ("" if same else "  <- differs from the plan file"))
else:
    say("TODO.md section: none")
if re.search(r"^## Open questions", text, re.M):
    say("It has an 'Open questions' section: read it.")
if open_:
    say("plan-bash: NOT ARCHIVABLE. Open tasks:")
    for t in open_:
        say(f"  - {t}")
else:
    say("plan-bash: NO OPEN TASKS. Check each done task against the files before archiving:")
    for t in done:
        say(f"  - {t}")
