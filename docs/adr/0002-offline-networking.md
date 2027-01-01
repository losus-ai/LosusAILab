---
status: accepted
date: 2027-01-01
decision-makers: Mark
---

# Run experiments on an internal-only Docker network

## Context and Problem Statement

The goal is a coding agent whose model traffic and tooling stay local, so prompts and code do not leave the Spark.

## Considered Options

* vLLM and OpenCode in Docker Compose on an internal-only network

No alternative was recorded in the earlier draft.

## Decision Outcome

Chosen option: "vLLM and OpenCode in Docker Compose on an internal-only network", because model traffic and tooling stay on the Spark.

* Run vLLM and OpenCode in Docker Compose on a network with `internal: true`.
* Download model weights once in a separate `download` profile with internet, then run vLLM with `HF_HUB_OFFLINE=1`.
* Disable OpenCode sharing and autoupdate, and set `small_model` to the local model.
* Use native Docker Engine with the NVIDIA runtime, not Docker Desktop.

### Consequences

* Neutral, because vLLM publishes no ports; other containers must join `llm-net` to reach it.
* Bad, because reaching the model from a Mac or Open WebUI needs a deliberate second network, which weakens the guarantee for that service.
* Bad, because OpenCode's config keys and defaults are from memory and must be verified.

### Confirmation

Pending. The verification tasks and the offline check in [plan 0001](../plans/archive/0001-nemotron-opencode.md) have not been run.

## More Information

* Spec: [nemotron-opencode](../specs/nemotron-opencode.md)
* Reformatted to MADR on 2027-01-01. The earlier status read "accepted, pending verification".
