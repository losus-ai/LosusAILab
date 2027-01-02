# Running OpenCode only in its guarded container

OpenCode installed on the host can read `.env` files, run commands and reach the internet. This process removes that
copy and makes the `opencode` command start the offline container instead.

```mermaid
flowchart LR
    C[opencode command] -->|serve, version, help| P[panel.zsh]
    C -->|anything else| R[root.zsh on the current folder]
    P --> K[Container: secrets hidden, no internet]
    R --> K
    K --> V[vLLM on the Spark]
```

## Prerequisites

- The experiment set up on the DGX Spark: weights downloaded and Docker with the NVIDIA runtime
  (see [the experiment README](../../experiments/nemotron-opencode/README.md)).
- `~/.local/bin` on your `PATH`, ahead of the folder npm installs global commands into.

## Steps

1. Stop the host copy's background server, then remove both 1.x and 2.x. OpenCode 2.x leaves a server running after
   you close it, and **uninstalling does not stop it**; the Web Panel will connect to it.
   ```zsh
   opencode service stop
   npm uninstall -g @opencode/cli opencode-ai
   ```
   If the package is already gone, find a leftover server and stop it by its process id (containers' servers run from
   `/usr/local` and are not listed):
   ```zsh
   pgrep -af '\.nvm/.*opencode.*serve'
   kill <pid>
   ```
2. From the repo root, link the guarded command:
   ```zsh
   ln -s "$PWD/experiments/nemotron-opencode/opencode-guarded.zsh" ~/.local/bin/opencode
   ```
3. Check what `opencode` now means. It must be the link, listed first:
   ```zsh
   rehash
   type -a opencode
   ```
4. Check the guards:
   ```zsh
   zsh experiments/nemotron-opencode/root.zsh check
   ```
5. Use it from a project folder: `opencode` for the interactive screen, `opencode run "..."` for one prompt.

## In a browser on another device

The same guarded container serves OpenCode's web app to your other Tailscale devices, such as a Mac.

1. On the Spark, from the project folder you want open (keep it running; Ctrl-C stops it):
   ```zsh
   zsh <repo>/experiments/nemotron-opencode/web.zsh
   ```
2. Wait for `server listening`, then open the `http://<tailscale-ip>:47097/?password=...` link it printed.

The port listens only on the Spark's Tailscale address, and every tailnet device your access rules allow still needs
the password, which is new each run. The link holds the password, so do not share it. `docs-check` does not run when
the web server stops; run `/docs-check` in the session.

## Expected output

- `root.zsh check` ends with `0 readable` and `internet: blocked`.
- `opencode --version` prints the version pinned in the image.
- In your home folder, `/`, a hidden folder under home, or a `secrets`, `tokens`, `.ssh` or `.git` folder, it prints
  `refusing to open` and stops.
- When an interactive or one-shot session ends, `docs-check` reports on docs with uncommitted changes (if the
  `docs-hub` plugin is present).

## What it does not cover

- **Deliberate bypass.** Reinstalling OpenCode, running it with `npx` or by full path gives an unguarded copy.
- **Secrets in ordinary files.** Hiding goes by file and folder name.
- **Files created or renamed during a session.** They are not hidden until the next start.
- **Other agents and editor plugins** that bring their own copy of OpenCode.
- **The JetBrains Web Panel** panel loads with `panel.zsh` as its OpenCode path (plugin 2.17.1), but prompts do not send yet; see
  [the experiment README](../../experiments/nemotron-opencode/README.md).

## Troubleshooting

- `command not found: opencode`: `~/.local/bin` is not on `PATH`, or the repo moved and the link is broken. Repeat step 2.
- `type -a opencode` lists an npm folder first: repeat step 1.
- The web server refuses to start: it needs a password (`OPENCODE_SERVER_PASSWORD` or `OPENCODE_PASSWORD`), which the
  plugin sets itself.

## Related docs

- [nemotron-opencode specification](../specs/nemotron-opencode.md)
- [ADR 0002: offline networking](../adr/0002-offline-networking.md)
