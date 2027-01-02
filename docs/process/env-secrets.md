# Keeping `.env` secrets away from coding agents

A `.gitignore` entry keeps a file out of commits. Do not rely on it to keep an agent from reading the file.

The tool behaviour below was read from the vendors' docs on 2027-01-02. Apart from the tests noted here, it has not been tested here, and it can change between versions.

Tested 2027-01-02 with a fake file: Claude Code read a `project.env` under the home folder, and refused it once
`Read(~/**/*.env)` was added. Shell commands were not tested with Claude Code.

## What each tool does by default

| | Behaviour |
|---|---|
| [OpenCode 2.x](https://opencode.ai/docs/permissions/) | The read tool asks before opening `*.env` and `*.env.*` (`*.env.example` is allowed). Shell commands are allowed, with no `.env` rule, so `cat .env` is not covered |
| [Claude Code](https://code.claude.com/docs/en/permissions) | No default block. It needs `Read` deny rules. Those cover its file tools and commands it recognizes, such as `cat`, but not every way a shell command can open a file |
| [Claude Code worktrees](https://code.claude.com/docs/en/worktrees) | A new worktree has no gitignored files. `.worktreeinclude` in the project root lists the ones to copy in |

Assume any other agent with a shell can read any file your user account can read, until you have checked.

## Prerequisites

- zsh, and the agent you want to restrict.
- For the container option: Docker, as used by [the guarded OpenCode process](guarded-opencode.md).

## Naming

End every secrets file in `.env`, with the project first and the environment in the middle: `myproject.env`,
`myproject.local.env`, `myproject.prod.env`. One `*.env` rule covers them all, and they sort together by project.
A `.env.` prefix (`.env.myproject`) hides the file and is missed by `*.env`. Where a framework requires a name such
as `.env.local` inside a project, deny `*.env.*` as well, which also blocks `.env.example`.

## Steps

1. Keep one env file per project outside the repository, readable only by you. Every worktree then uses the same file, and it cannot be committed by accident.

   ```zsh
   mkdir -p ~/.config/myproject
   touch ~/.config/myproject/project.env
   chmod 600 ~/.config/myproject/project.env
   ```

   The file mode keeps out other users, not an agent running as you.

2. Pass the file only to the program that needs it:

   ```zsh
   docker compose \
     --env-file ~/.config/myproject/project.env \
     up -d
   ```

   `--env-file` fills in variables in the compose file; each service still has to name the ones it receives. Do not `source` the file in the shell you start an agent from: the agent inherits the variables, and `env` prints them.

3. Deny env files to the agent. `./` means the folder you work in, so a rule for `./.env` does not cover a file in your home folder; `~/**/*.env` covers `.env` and names like `project.env` anywhere under it. For Claude Code, in `~/.claude/settings.json`:

   ```json
   {
     "permissions": {
       "deny": ["Read(~/**/*.env)", "Read(./.env)", "Read(./.env.*)"]
     }
   }
   ```

   [`deny-env-reads.zsh`](../../scripts/deny-env-reads.zsh) adds these for you, and the OpenCode
   rules [below](#a-backstop-for-opencode-started-without-the-guard), keeping your other settings and saving backups:

   ```zsh
   zsh scripts/deny-env-reads.zsh
   ```

   This is not a complete barrier for shell commands. Claude Code's sandbox is the control for those.

4. Where the secret matters, run the agent in a container that never mounts the env file.

## A backstop for OpenCode started without the guard

`zsh scripts/deny-env-reads.zsh` adds these to `~/.config/opencode/opencode.json`, at the end because the last
matching rule wins:

```json
{
  "permissions": [
    { "action": "shell", "resource": "*", "effect": "ask" },
    { "action": "read", "resource": "*.env", "effect": "deny" }
  ]
}
```

Tested 2027-01-02 with OpenCode 2.7.0 from the local image and a fake `project.env`, in non-interactive runs: without
the rules `cat` printed the file; with them the read tool was denied and the shell command was refused. In an
interactive session a shell command prompts instead, and approving it still shows the file. Whether a project's own
config can override these rules has not been tested. This does not confine OpenCode the way the container does.

## What this repo's OpenCode container does

[`root_mounts.py`](../../experiments/nemotron-opencode/root_mounts.py) covers secret-named files and folders inside the mounted project when the container starts. Limits:

- It goes by name only. A secret pasted into an ordinary file stays readable.
- A secret file created after the container starts is not covered.
- It protects only what runs in that container, not an OpenCode or Claude Code started on the host.

The experiment's launch scripts read their own settings from `~/.config/losus-ai/nemotron-opencode.env`, or else
`~/.config/nemotron-opencode.env`, when one exists
([`env.zsh`](../../experiments/nemotron-opencode/env.zsh)).

## Related docs

- [Running OpenCode only in its guarded container](guarded-opencode.md)
