#!/usr/bin/env python3
"""Print a markdown table of all experiments."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / "experiments"
print("| Experiment | Version | Status | Hardware | Episode |\n|---|---|---|---|---|")
for d in sorted(root.iterdir()):
    f = d / "experiment.json"
    if not f.exists():
        continue
    m = json.loads(f.read_text())
    v = (d / "VERSION").read_text().strip() if (d / "VERSION").exists() else "-"
    print(f"| {m['title']} | {m['name']}/v{v} | {m['status']} | {m['hardware']} | {m.get('episode') or '-'} |")
