---
status: archived
date: 2027-01-01
specs: [specs/nemotron-opencode.md]
adr: [adr/0001-repo-layout-and-versioning.md, adr/0002-offline-networking.md]
---

# nemotron-opencode Implementation Plan

## Goal

Run the [nemotron-opencode experiment](../../specs/nemotron-opencode.md) offline on the Spark and release its first version.

## Context

Run the verification tasks first and build nothing until their results are recorded.

## Tasks

### Verification

- [x] Confirm native Docker: `docker context ls` shows `default`; `docker info` lists the `nvidia` runtime; a CUDA base image runs `nvidia-smi` with `--gpus all`
- [x] Confirm free disk and memory; check what else uses the GPU (for example the gemma4 container) and pick a safe `--gpu-memory-utilization`
- [x] Check the NVIDIA Nemotron-on-Spark playbook and the model card for the exact vLLM image tag, flags, `--tool-call-parser`, and reasoning parser
- [x] Check that the vLLM image actually starts this checkpoint on GB10
- [x] Check OpenCode docs for the config keys (`share`, `autoupdate`, `small_model`, provider options) and any startup network calls
- [x] Confirm the LosusAILab scaffold matches these docs

### Build

- [x] Place the scaffold in the repo and fix any compose or config values found wrong in verification
- [x] Download weights (`docker compose --profile download run --rm download`), `docker compose up -d vllm`, test `/v1/models` and a chat completion from a container on `llm-net`
- [x] Build and run the `opencode` service; run a small coding task in `workspace/`
- [x] Prove offline: the `opencode` and `vllm` containers cannot reach the internet
- [x] Record results in `experiments/nemotron-opencode/README.md`; set `experiment.json` status to `tested`
- [x] Enable release-please permissions in GitHub settings ("Allow GitHub Actions to create and approve pull requests"); tag the first release

## Notes

### Result log

Run 2027-01-01 on spark-db62 with temporary containers, since removed. Nothing was built.

1. **Native Docker: confirmed.** Context `default`, runtimes include `nvidia`, and `nvidia/cuda:12.4.0-base-ubuntu22.04` with `--gpus all` listed the GB10.
2. **Disk and memory: confirmed.** 622 GB disk and 109 GiB memory free before the test, no model loaded in `ollama-server` (the "gemma4 container"). vLLM at 0.6 took 73 GiB, leaving 33 GiB available. Running `gemma4:26b` (18 GB) at the same time was not tested.
3. **Image and flags: confirmed, with gaps in the scaffold.** The model card gives `--tool-call-parser qwen3_coder`, `--reasoning-parser-plugin nano_v3_reasoning_parser.py` and `--reasoning-parser nano_v3`. For DGX Spark it names the NGC `vllm:25.12.post1-py3` container, not `v0.20.0` (the playbook's `v0.20.0` recipe is for a different Nemotron 3 Nano checkpoint). The card also suggests `--kv-cache-dtype fp8` and `VLLM_USE_FLASHINFER_MOE_FP8=1`; neither was tested.
4. **vLLM starts the checkpoint: confirmed.** `vllm/vllm-openai:v0.20.0`, 65536 context, 0.6 memory, offline on an internal network, with the parser flags above. Chat, reasoning off and a tool call all worked.
5. **OpenCode config and startup calls: keys confirmed, offline use not reproduced.** 1.19.6 accepts `share`, `autoupdate`, `small_model` and the provider block. Offline it tries to fetch `models.opencode.ai`, install `@opencode-ai/plugin` from npm, and download ripgrep from GitHub. Without ripgrep its search tools fail. With ripgrep installed, search worked, and three of three read-and-edit trials fixed the bug. `OPENCODE_DISABLE_MODELS_FETCH=1` was set for the later runs, which logged no network errors. The current web docs describe a newer config format (`providers`, `update`) and mark `autoupdate` and `small_model` deprecated.
6. **Scaffold matches the docs: not reproduced.**
   - `TOOL_PARSER` is unset (`CHECK_MODEL_CARD`) and the reasoning parser flags are missing.
   - The `opencode` image has no ripgrep and does not pin `opencode-ai`.
   - ADR 0002 says other containers must join `llm-net` to reach vLLM. The host can also reach it by container IP.
   - OpenCode still lists hosted `opencode/*-free` models next to the local one.
   - `VERSION` and the release-please manifest already say `1.0.0` for an untested draft.
   - `release.yml` uses `ubuntu-latest`.

### Scaffold fixes

Applied 2027-01-01 and checked by running the compose file under a temporary project name, against the verification weights volume.

- Parsers: `qwen3_coder` by default, plus the `nano_v3` reasoning parser. The `download` service now saves the plugin to a fixed path.
- `opencode` image: ripgrep, `opencode-ai@1.19.6`, its plugin package, and the models fetch disabled. No network errors in an offline run.
- `opencode` runs as uid 1000 (`node`). The old `dev` user could not write to the workspace (found while testing these fixes).
- Only the `spark` provider is listed.
- Version and release manifest reset to `0.0.0`; the first release should be `1.0.0` (from release-please's source, not run).
- `release.yml` pinned to `ubuntu-24.04`.
- Search-and-edit trials: 4 of 5 fixed the bug; in the other the model asked what to add, as the prompt ("so it adds") was terse. One earlier run printed a tool call as plain text.
- Open: the host can still reach vLLM by container IP, which ADR 0002 does not say. `TOOL_PARSER=` in `.env.example` is unchanged; the compose default applies.

### Build run

2027-01-01, project `nemotron-local`, steps 1 to 5.

- Download: weights and parser plugin saved to the project volume.
- `docker compose up -d vllm`: started; `/v1/models` listed `nemotron-3-nano`; chat completion finished with `stop`.
- OpenCode coding task in `workspace/`: `node --test` 3 passed, 0 failed, re-run outside OpenCode.
- Offline: `fetch` from `opencode` and TCP or DNS from `vllm` all failed to reach outside addresses; `vllm` has no default route; the network is `internal=true`.
- Step 6 was done after this run, see Release.

### Release

2027-01-01: the `losus-ai` organization was set to let Actions create pull requests. [PR #2](https://github.com/losus-ai/LosusAILab/pull/2) was merged (`840ae54`), and release-please published [nemotron-opencode/v1.0.0](https://github.com/losus-ai/LosusAILab/releases/tag/nemotron-opencode/v1.0.0). At that tag, `VERSION` is `1.0.0` and `experiment.json` says `tested`.

### Follow-ups at archive

Carried from `TODO.md`; none of them are tasks of this plan.

- Link the tagged release from the YouTube episode README.
- Decide on a Claude Code (Anthropic Messages API) route as a second experiment. Deferred: later experiment.
- Nemotron 3 Super experiment. Deferred: out of scope for this one.
