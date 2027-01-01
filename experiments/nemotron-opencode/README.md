# nemotron-opencode

Nemotron 3 Nano served by vLLM on a DGX Spark, driven by OpenCode, on a Docker
network with no internet route.

Status: draft. Not yet tested on hardware.

## Run
1. `cp .env.example .env` and set `HF_TOKEN` and `TOOL_PARSER` (see the model card).
2. Download weights once (needs internet): `docker compose --profile download run --rm download`
3. Start the model (offline): `docker compose up -d vllm`
4. Coding agent: `docker compose run --rm opencode`

## Notes
- vLLM has no published ports. Put other containers on `llm-net` to reach it.
- `--gpu-memory-utilization 0.6` leaves room for other GPU containers.
- Requires native Docker with the NVIDIA runtime (not Docker Desktop).
