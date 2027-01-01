# nemotron-opencode

Nemotron 3 Nano served by vLLM on a DGX Spark, driven by OpenCode, on a Docker
network with no internet route.

Status: draft. Not yet tested on hardware.

## Run
1. `cp .env.example .env` and set `HF_TOKEN` if needed. The parsers default to the model card's values.
2. Download weights once (needs internet): `docker compose --profile download run --rm download`
3. Start the model (offline): `docker compose up -d vllm`
4. Coding agent: `docker compose run --rm opencode`

## Notes
- vLLM has no published ports. Put other containers on `llm-net` to reach it. The Spark host can
  also reach it by container IP.
- `--gpu-memory-utilization 0.6` leaves room for other GPU containers.
- Requires native Docker with the NVIDIA runtime (not Docker Desktop).

## Test requests
`http/*.http` holds requests for the IDE's HTTP client. vLLM publishes no ports, so run
`zsh http/tunnel.zsh` first (on the machine that runs the client), with `vllm` up.

## GPU and memory in nvtop

![nvtop on the DGX Spark while vLLM serves Nemotron 3 Nano](images/nvtop-gb10.png)

Captured 2027-01-01 while vLLM was handling a test request, with `--gpu-memory-utilization 0.6`.

| Reading | Meaning |
|---|---|
| `GPU 94%`, `POW 20 W` | Share of the sample period the GPU was executing something. It measures busy time, not how hard the GPU works. |
| `MEM 72.871Gi/105.604Gi` | GPU memory in use, out of what nvtop treats as available. The GB10 shares one memory pool with the CPU. The total appears to be current GPU use plus available system memory (not confirmed in nvtop's code). |
| `DEV MEM 74128MiB`, `69%` | The `VLLM::EngineCore` share. vLLM reserves it at startup, so it stays flat whether idle or busy. The weights are about 31 GB; most of the rest is KV cache. |
| `DEV% 0%` | Conflicts with the 94% above. Per-process utilization seems unreliable on this chip, so read the top bar. |
| `CPU 89%`, `HOST MEM 3025MiB` | vLLM's ordinary processor and memory use. |
| `MEM N/A MHz` | No separate memory clock is reported. |
| `TYPE` `C` | A compute process. The desktop processes, cropped out here, use about 0.5 GiB of the total. |
