---
status: active
date: 2027-01-01
specs: [specs/nemotron-opencode.md]
adr: [adr/0001-repo-layout-and-versioning.md, adr/0002-offline-networking.md]
---

# nemotron-opencode Implementation Plan

## Goal

Run the [nemotron-opencode experiment](../specs/nemotron-opencode.md) offline on the Spark and release its first version.

## Context

Run the verification tasks first and build nothing until their results are recorded.

## Tasks

### Verification

- [ ] Confirm native Docker: `docker context ls` shows `default`; `docker info` lists the `nvidia` runtime; a CUDA base image runs `nvidia-smi` with `--gpus all`
- [ ] Confirm free disk and memory; check what else uses the GPU (for example the gemma4 container) and pick a safe `--gpu-memory-utilization`
- [ ] Check the NVIDIA Nemotron-on-Spark playbook and the model card for the exact vLLM image tag, flags, `--tool-call-parser`, and reasoning parser
- [ ] Check that the vLLM image actually starts this checkpoint on GB10
- [ ] Check OpenCode docs for the config keys (`share`, `autoupdate`, `small_model`, provider options) and any startup network calls
- [ ] Confirm the LosusAILab scaffold matches these docs

### Build

- [ ] Place the scaffold in the repo and fix any compose or config values found wrong in verification
- [ ] Download weights (`docker compose --profile download run --rm download`), `docker compose up -d vllm`, test `/v1/models` and a chat completion from a container on `llm-net`
- [ ] Build and run the `opencode` service; run a small coding task in `workspace/`
- [ ] Prove offline: the `opencode` and `vllm` containers cannot reach the internet
- [ ] Record results in `experiments/nemotron-opencode/README.md`; set `experiment.json` status to `tested`
- [ ] Enable release-please permissions in GitHub settings ("Allow GitHub Actions to create and approve pull requests"); tag the first release

## Notes

### Result log

(Fill in: each verification as confirmed or not reproduced.)
