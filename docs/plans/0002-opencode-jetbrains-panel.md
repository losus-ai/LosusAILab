---
status: active
date: 2027-01-02
specs: [specs/nemotron-opencode.md]
adr: [adr/0002-offline-networking.md]
---

# OpenCode Web Panel in JetBrains Implementation Plan

## Goal

Use the local Nemotron + OpenCode stack from inside a JetBrains IDE through the OpenCode Web Panel plugin (JetBrains Marketplace plugin 32384), without sending prompts or code off the Spark.

## Context

- The Marketplace page describes the plugin as embedding the official OpenCode web UI in the IDE, with sessions scoped to the current project. The page did not state the required OpenCode version, how the plugin connects (launch vs URL, port, auth), or the supported IDE versions. The idea that it needs OpenCode 2.x is a hypothesis, not a finding.
- OpenCode 1.x and 2.x are separate packages: `opencode-ai` and `@opencode/cli`. The 2.x package installs both `opencode` and `opencode2`. The experiment has run 2.7.0 since release 1.2.0 ([plan 0003](0003-opencode-2x-migration.md)), so this plan can start.
- OpenCode's web mode (1.x docs) serves a UI from `opencode web`, with `--port`, `--hostname` (default 127.0.0.1) and `OPENCODE_SERVER_PASSWORD` for auth. Re-check all of this for 2.x.
- The experiment runs OpenCode inside a container on an internal-only Docker network ([offline networking ADR](../adr/0002-offline-networking.md)), which publishes no ports. A JetBrains IDE outside the container cannot reach it as is.
- Unknown: where the IDE runs (Mac with files on the Spark, JetBrains Remote Development or Gateway to the Spark, or the Spark itself).

## Tasks

### Verify first (build nothing yet)

- [ ] Read the plugin's full listing and repository: required OpenCode version and binary name, whether it launches OpenCode itself or connects to a URL, how it passes port and password, supported IDE versions
- [x] Record where the JetBrains IDE runs and which IDE and version (Mac local, Remote Development to the Spark, or on the Spark)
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
- The idea is to start this once OpenCode 2.x is in place, which it now is.

Findings from 2027-01-01 (PyCharm 2026.3.1 remote development to the Spark, plugin 2.17.0), to recheck on 2.x:

- With OpenCode 1.19.6 on the host, the plugin started the server on `127.0.0.1:4096`, but the panel's page got `401` and did not load. The cause is unproven; a password not passed to the panel's browser under remote development is a guess.
- The plugin's settings screen said its IDE commands require OpenCode 2.x.
- The plugin has a setting for the OpenCode program path, and none was found for connecting to a running server. It started `opencode serve --hostname 127.0.0.1 --port 0 --print-logs` in the project folder, with `OPENCODE_SERVER_PASSWORD` and `OPENCODE_PASSWORD` in the environment.
- A wrapper script set as that path ran the 1.19.6 server in the offline container, at the same project path as on the host, with secret files hidden and a relay on `127.0.0.1`. Tested on the Spark without the IDE: the web page loaded, the model replied and there was no internet route. It was never seen to load in the panel, and it was removed without being committed.
- On 2.7.0, `opencode serve` starts the API and web server. The API required the password; the bare page did not.
- The plugin's server on the host is not protected: no file hiding and no internet block.

Findings on 2.7.0, same day (IDE: PyCharm 2026.3.1 on the Mac, remote development over SSH to the Spark):

- `panel.zsh` set as the plugin's OpenCode path, in Dedicated Server mode, ran the server in the offline container. The plugin reported it started and loaded the page with status 200, but the panel showed "No OpenCode server found". The cause is unproven. Old browser data for port 4096 is a guess; the relay now uses 47096, and the panel has not been confirmed to work on it.
- A signed-in headless Chrome on the Spark opened the same web app on the project, with the local model.
- `web.zsh` serves the web app on the Spark's Tailscale address, password protected. The owner confirmed it works in a browser on the Mac. It is a route outside the plugin, not yet recorded as the chosen path.
- A variant of `panel.zsh` that listened on the Tailscale address did not work: the plugin reported that no server address was given within 60 seconds. That it accepts only `127.0.0.1` is inferred. The variant was removed; `web.zsh` covers use over Tailscale.
- Reported to the plugin's author: [intellij-opencode-web-panel issue #26](https://github.com/moritzfl/intellij-opencode-web-panel/issues/26). The author fixed it in 2.17.1.
- 2027-01-02: with `ssh -N -L 47096:127.0.0.1:47096` from the Mac over Tailscale, the web app loads in the Mac browser, but the panel still shows "Can't reach OpenCode ... http://127.0.0.1:47096". The cause was in the plugin (see the next line). The owner reported the panel working in an IDE opened on the Spark.
- 2027-01-02: with plugin 2.17.1 the panel loads on the Mac under remote development, with `panel.zsh` as the path and no port forwarding (confirmed by the owner). The plugin now authenticates on the IDE backend. Right after updating the plugin in a running IDE, "Goal failed to start" and "Couldn't load Settings" appeared; neither was reported after restarting the remote backend. A prompt then failed with "can't reach OpenCode": only `GET` requests reached the server, no `POST`, while a `POST` sent through the same relay from the Spark succeeded.
- Result log: record each verification as confirmed or not reproduced.
