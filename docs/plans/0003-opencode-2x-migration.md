---
status: active
date: 2027-01-01
specs: [specs/nemotron-opencode.md]
adr: [adr/0002-offline-networking.md]
---

# OpenCode 2.x migration Implementation Plan

## Goal

Run the nemotron-opencode experiment on OpenCode 2.x with the same commands and the same offline guarantee.

## Context

[Plan 0001](archive/0001-nemotron-opencode.md) was built and released on OpenCode 1.19.6 (`opencode-ai`). OpenCode 2.x
is a different package, `@opencode/cli`, with a different config format.

## Tasks

- [x] Trial 2.7.0 against the local model in a separate image, with no internet route
- [x] Install `@opencode/cli@2.7.0` in the image and drop the separate plugin package
- [x] Disable the model catalogue fetch and the hosted free models
- [x] Rewrite `opencode.json` in the 2.x format
- [x] Rewrite the ask and deny rules in `root_mounts.py` as a 2.x `permissions` list
- [x] Check workspace mode, project-root mode and the interactive screen
- [x] Update the experiment README and the spec
- [ ] Rerun the `slugify` task from plan 0001 on 2.7.0
- [ ] Check `zsh run.zsh share` with the 2.7.0 image

## Notes

Result log (2027-01-01, on the Spark):

- Trial: the read tool was refused on `.env` by a rule; `cat .env` and an edit were refused with nobody to approve
  them; an approved edit fixed the bug 3 of 3 times; the web server's API required the password; the `math.mjs` fix
  also worked on the interactive screen.
- `opencode models` listed only `spark/nemotron-3-nano`.
- Workspace mode fixed a one-line bug; its log had no error or warning lines.
- `zsh root.zsh check`: 929 hidden paths, 0 readable, internet blocked. The global rules loaded, and a shell command
  with nobody to approve it was refused.
- The interactive screen opened through `compose run` with the local model.
- ADR 0002 names `small_model`, a 1.x key. The 2.x config does not set it; `enabled_providers` leaves only the local model.
