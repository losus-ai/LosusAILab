---
status: draft
date: 2027-01-02
---

# nemotron-opencode Specification

## Summary

Serve a Nemotron 3 model on a DGX Spark with vLLM and drive it from OpenCode in containers.

## Goals

- A coding agent with no internet route at runtime.

## Design

### Components

- `vllm`: image `vllm/vllm-openai:v0.20.0`, model `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-FP8`, served as `nemotron-3-nano`, port 8000 inside `llm-net`; vLLM itself publishes nothing.
- `gateway`: a relay on `llm-net` and an ordinary network, started by `run.zsh`. It publishes port 8000 on `127.0.0.1`, or on `TAILNET_IP` when the env file sets it (`~/.config/nemotron-opencode.env`, else `~/.config/losus-ai/nemotron-opencode/.env`, else `.env` in the experiment folder), never on all addresses. The model has no password.
- `download`: one-time weight fetch (profile `download`, has internet).
- `opencode`: Node image with `@opencode/cli` (OpenCode 2.x), config pointing at `http://vllm:8000/v1`.

### Requirements

- GPU access via native Docker with the NVIDIA runtime.
- Tool calling enabled in vLLM with the parser named on the model card.
- Context length at least 65536.
- GPU memory utilization 0.6 so other GPU containers fit in 128 GB.

### Out of scope

Nemotron 3 Super (needs the cu130 nightly image and NVFP4 flags); separate experiment.

## Open questions

Verify, do not assume.

- Does the pinned vLLM image support this FP8 checkpoint on GB10 (sm_121)? Earlier reports of Triton/sm_121 failures exist for other stacks.
- Correct `--tool-call-parser` and any reasoning-parser flag.
- Whether OpenCode needs any network at startup, and which config keys disable its sharing, autoupdate, and model catalog fetch.
- Whether Nano 30B-A3B is good enough at agentic tool calling with OpenCode.
- Whether a Claude Code route (Anthropic Messages endpoint) is wanted as a second experiment.

## Related docs

- [Running OpenCode only in its guarded container](../process/guarded-opencode.md)
