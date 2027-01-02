# TODO

## 0001 Nemotron OpenCode

_Archived 2027-01-01 — see [docs/plans/archive/0001-nemotron-opencode.md](archive/0001-nemotron-opencode.md)_

## 0002 OpenCode Web Panel in JetBrains

- [ ] Read the plugin's full listing and repository: required OpenCode version and binary name, whether it launches OpenCode itself or connects to a URL, how it passes port and password, supported IDE versions
- [x] Record where the JetBrains IDE runs and which IDE and version (Mac local, Remote Development to the Spark, or on the Spark)
- [x] Confirm from the 2.x migration session which OpenCode version and binary the experiment uses
- [ ] Check how 2.x starts its server (shared background service vs `web` command), what it listens on, and whether it makes outbound calls
- [ ] Check how the plugin maps the IDE project path to the OpenCode working directory, given the container mounts `/workspace`
- [ ] Note the Marketplace plugin's trust: publisher, source repo, last update. It will see project files and talk to a local server
- [ ] Decide and record the path, including what it changes in the offline networking decision
- [ ] Update the experiment compose and OpenCode config for the chosen path (pinned OpenCode version, published port or tunnel, password)
- [ ] Install the plugin in the IDE and open the panel against the test project
- [ ] Confirm a session uses the local model and is scoped to the right project
- [ ] Re-run the offline check: no outbound traffic from the OpenCode and vLLM containers, and a password is required for the exposed port
- [ ] Document setup in the experiment README; bump the experiment version

## 0003 OpenCode 2.x migration

- [x] Trial 2.7.0 against the local model in a separate image, with no internet route
- [x] Install `@opencode/cli@2.7.0` in the image and drop the separate plugin package
- [x] Disable the model catalogue fetch and the hosted free models
- [x] Rewrite `opencode.json` in the 2.x format
- [x] Rewrite the ask and deny rules in `root_mounts.py` as a 2.x `permissions` list
- [x] Check workspace mode, project-root mode and the interactive screen
- [x] Update the experiment README and the spec
- [ ] Rerun the `slugify` task from plan 0001 on 2.7.0
- [ ] Check `zsh run.zsh share` with the 2.7.0 image

## Next steps

### 0002 OpenCode Web Panel in JetBrains

1. Verify the plugin's requirements, then choose the path.

### 0003 OpenCode 2.x migration

1. Rerun the `slugify` task and check `share` on 2.7.0.
