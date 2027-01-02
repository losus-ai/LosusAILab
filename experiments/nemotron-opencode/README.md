# nemotron-opencode

Nemotron 3 Nano served by vLLM on a DGX Spark, driven by OpenCode, on a Docker
network with no internet route.

Runs **OpenCode 2.7.0** (`@opencode/cli`, pinned in `opencode/Dockerfile`). Status: tested on a DGX Spark, 2027-01-02.

## Results
On OpenCode 2.7.0, offline:

- It fixed a one-line bug, and `root.zsh check` passed: hidden files read as empty and there was no internet.
- The global rules loaded, and a shell command with nobody to approve it was refused.
- `/plan-bash` answered correctly for an archived plan (14 s) and for a plan with open tasks (25 s).
- The web app from `web.zsh` answered prompts in a browser on a Mac over Tailscale.
- vLLM `v0.20.0` serves the FP8 checkpoint; at 65536 context with `--gpu-memory-utilization 0.6` it took about 73 GiB.

These are small tasks, not a measure of larger agent work.

## Run
1. Put your settings in a file outside the repo, and set `HF_TOKEN` there if needed. The parsers default to the model card's values.
   ```zsh
   mkdir -p ~/.config/losus-ai/nemotron-opencode
   cp -n .env.example ~/.config/losus-ai/nemotron-opencode/.env
   chmod 600 ~/.config/losus-ai/nemotron-opencode/.env
   ```
   The scripts use `~/.config/nemotron-opencode.env` if you keep a single file there, then that folder's file, and
   `.env` in this folder otherwise.
2. Download weights once (needs internet): `zsh run.zsh download`
3. Start the model (offline): `zsh run.zsh start`
4. Coding agent: `zsh run.zsh`

A `docker compose` command typed by hand does not see the outside file unless you add
`--env-file ~/.config/losus-ai/nemotron-opencode/.env`.

## Notes
- vLLM has no published ports. Put other containers on `llm-net` to reach it. `run.zsh` also starts a relay that puts the
  model on the Spark's `localhost:8000`; it stays until `zsh run.zsh stop`. The model has no password.
- To have the relay listen on your Tailscale address instead, add `TAILNET_IP=<output of tailscale ip -4>` to your env file.
  Every device your tailnet rules allow can then use the model. To move a running relay, `zsh run.zsh stop` first.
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
- Files and folders with secret-like names, and every `.git`, are hidden. Your global `CLAUDE.md` rules are loaded, except those about tickets,
  email and message drafts.
- It asks before each shell command or edit. The container has no `git`, Docker or database tools.
- If you have the Claude Code plugins `plan-bash`, `planning-docs` and `docs-hub`, their skills and a
  `/docs-check <path/to/docs>` command are added. The container compares with a copy of the docs as committed when
  it started, never `.git`. When you exit, the same check runs on the host for docs with uncommitted changes.
- Not covered: a secret pasted into an ordinary file, and files created or renamed after it starts.
- The context window is 131072 (`MAX_LEN`).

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

The panel loads the project with the local model selected. With 2.17.1, a prompt sent from here does not reach the
server yet ([plugin issue #26](https://github.com/moritzfl/intellij-opencode-web-panel/issues/26), open):

![The OpenCode panel loaded in PyCharm with Nemotron 3 Nano selected and a prompt typed](images/opencode-web-panel.png)

## Test requests
`http/*.http` holds requests for the IDE's HTTP client, sent to `localhost:8000`. The relay that `run.zsh` starts serves
that on the Spark, which is also where requests run under JetBrains remote development. Without the relay, or from another
machine, run `zsh http/tunnel.zsh` there and leave it running. With `TAILNET_IP` set, change `@host` to that address.

From a shell on the Spark, `zsh http/curl.zsh` (or `chat "a question"`, or `tool`) sends the same kind of requests with
`curl`, with no forward needed.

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
