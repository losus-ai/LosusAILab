---
status: active
date: 2027-01-01
specs: [specs/nemotron-opencode.md]
adr: [adr/0002-offline-networking.md]
---

# OpenCode Web Panel in JetBrains Implementation Plan

## Goal

Use the local Nemotron + OpenCode stack from inside a JetBrains IDE through the OpenCode Web Panel plugin (JetBrains Marketplace plugin 32384), without sending prompts or code off the Spark.

## Context

- The Marketplace page describes the plugin as embedding the official OpenCode web UI in the IDE, with sessions scoped to the current project. The page did not state the required OpenCode version, how the plugin connects (launch vs URL, port, auth), or the supported IDE versions. The idea that it needs OpenCode 2.x is a hypothesis, not a finding.
- OpenCode 1.x and 2.x are separate packages: `opencode-ai` (binary `opencode`) and `@opencode/cli` (binary `opencode2`). A separate session is migrating the experiment to 2.x; this plan depends on its outcome.
- OpenCode's web mode (1.x docs) serves a UI from `opencode web`, with `--port`, `--hostname` (default 127.0.0.1) and `OPENCODE_SERVER_PASSWORD` for auth. Re-check all of this for 2.x.
- The experiment runs OpenCode inside a container on an internal-only Docker network ([offline networking ADR](../adr/0002-offline-networking.md)), which publishes no ports. A JetBrains IDE outside the container cannot reach it as is.
- Unknown: where the IDE runs (Mac with files on the Spark, JetBrains Remote Development or Gateway to the Spark, or the Spark itself).

## Tasks

### Verify first (build nothing yet)

- [ ] Read the plugin's full listing and repository: required OpenCode version and binary name, whether it launches OpenCode itself or connects to a URL, how it passes port and password, supported IDE versions
- [ ] Record where the JetBrains IDE runs and which IDE and version (Mac local, Remote Development to the Spark, or on the Spark)
- [x] Confirm from the 2.x migration session which OpenCode version and binary the experiment uses
- [ ] Check how 2.x starts its server (shared background service vs `web` command), what it listens on, and whether it makes outbound calls
- [ ] Check how the plugin maps the IDE project path to the OpenCode working directory, given the container mounts `/workspace`
- [ ] Note the Marketplace plugin's trust: publisher, source repo, last update. It will see project files and talk to a local server

### Choose the connection path (write an ADR once verified)

Candidate paths, to be confirmed or dropped by the checks above:

1. IDE on the Spark or via Remote Development: plugin launches OpenCode on the host, pointing at vLLM. Fewest moving parts if the plugin can launch a local binary.
2. IDE on the Mac, plugin connects to a URL: run `opencode` server in the container, publish its port bound to `127.0.0.1` on the Spark only, and reach it with an SSH tunnel (or Tailscale), with a server password set.
3. IDE on the Mac, plugin launches OpenCode locally: install OpenCode on the Mac and point its provider at the Spark's vLLM over Tailscale. Needs vLLM reachable from the Mac, which weakens the internal-network guarantee for vLLM.

- [ ] Decide and record the path, including what it changes in the offline networking decision

### Build (after the path is chosen)

- [ ] Update the experiment compose and OpenCode config for the chosen path (pinned OpenCode version, published port or tunnel, password)
- [ ] Install the plugin in the IDE and open the panel against the test project
- [ ] Confirm a session uses the local model and is scoped to the right project
- [ ] Re-run the offline check: no outbound traffic from the OpenCode and vLLM containers, and a password is required for the exposed port
- [ ] Document setup in the experiment README; bump the experiment version

## Notes

- An older, separate JetBrains plugin ([OpenCode UI on GitHub](https://github.com/LaiZhou/OpenCode_UI), plugin 29744) targets the `opencode` 1.x CLI. It is a fallback if the web panel does not fit, and is not part of this plan.
- OpenCode version and binary (from [plan 0003](0003-opencode-2x-migration.md)): 2.7.0, command `opencode`.
- Result log: record each verification as confirmed or not reproduced.
