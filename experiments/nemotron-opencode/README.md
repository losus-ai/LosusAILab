# nemotron-opencode

Nemotron 3 Nano served by vLLM on a DGX Spark, driven by OpenCode, on a Docker
network with no internet route.

Status: tested on a DGX Spark, 2027-01-01.

## Results
OpenCode is now 2.7.0. Checked on 2027-01-01, offline: it fixed a one-line bug, `root.zsh check` passed, the global
rules loaded and a shell command with nobody to approve it was refused. The measurements below are from 1.19.6.

- vLLM `v0.20.0` serves the FP8 checkpoint at 65536 context; with `--gpu-memory-utilization 0.6` it took about 73 GiB.
- `/v1/models` and a chat completion answered from a container on `llm-net`.
- OpenCode 1.19.6 wrote a `slugify` function that passed its three tests, in under a minute.
- Offline: the `opencode` and `vllm` containers reached none of the outside addresses tried, and `vllm` has no default route.
- Earlier trials were not perfect: 4 of 5 search-and-edit runs fixed the bug (the fifth asked for detail), and one run
  printed a tool call as text. These are small tasks, not a measure of larger agent work.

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

## Quick start
- `zsh run.zsh` starts the model and opens OpenCode in the container, with no internet route. `zsh run.zsh stop` frees the GPU.
- `zsh run.zsh share` also makes the model reachable from your other machines over Tailscale.
- `share` adds a relay on the Spark's Tailscale address. The model has no password, so any device your tailnet
  allows can use it. The model and the container's OpenCode stay without an internet route.

## On your whole project root
`zsh root.zsh` opens the container's OpenCode on `~/LosusAI/Projects` (or `ROOT=...`). `zsh root.zsh check` proves
the hidden files read as empty and there is no internet.
- Files and folders with secret-like names, and every `.git`, are hidden. Your global `CLAUDE.md` rules are loaded.
- It asks before each shell command or edit. The container has no `git`, Docker or database tools.
- If you have the Claude Code plugins `plan-bash`, `bug-bash`, `planning-docs` and `docs-hub`, their skills and a
  `/docs-check <path/to/docs>` command are added. The container compares with a copy of the docs as committed when
  it started, never `.git`. When you exit, the same check runs on the host for docs with uncommitted changes.
- Not covered: a secret pasted into an ordinary file, and files created or renamed after it starts.
- The context window is now 131072 (`MAX_LEN`). The results above were measured at 65536.

In a session, `/plan-bash 7` checks one numbered plan and `/docs-check docs` checks a docs folder. From a folder that
holds several projects, add the project: `/plan-bash 7 losus-ai/LosusAILab`.

## Keep `opencode` guarded on the host
Remove any host install and link `opencode-guarded.zsh` as `~/.local/bin/opencode`, so the command always starts the
container. Steps and limits: [guarded OpenCode](../../docs/process/guarded-opencode.md).

## Use it from a Mac over Tailscale

With Tailscale on both machines, run this on the Spark from the project folder you want open:

```zsh
zsh <repo>/experiments/nemotron-opencode/web.zsh
```

Wait for `server listening`, then open the link it prints in a browser on the Mac. The link holds a password that is new
each run. Ctrl-C stops the server.

### PyCharm panel

The [OpenCode Web Panel](https://plugins.jetbrains.com/plugin/32384-opencode-web-panel) **loads** in PyCharm on the
Mac, with remote development to the Spark, from plugin **2.17.1**, but **prompts do not send yet**: the panel shows
"can't reach OpenCode". Use `web.zsh` in a browser to work from the Mac.

1. Install or update the plugin to 2.17.1 or later, then restart the IDE's remote backend.
2. In its settings choose **Dedicated Server**, and set the custom path to `panel.zsh` in this folder.
3. Open the panel.

![OpenCode Web Panel settings: Dedicated Server with a custom executable path](images/opencode-web-panel-settings.png)

Use `panel.zsh`, not the `panel-tailnet.zsh` shown in the screenshot: the plugin does not accept a Tailscale address
and gives up after 60 seconds.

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
