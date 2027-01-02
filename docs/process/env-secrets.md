# Keeping `.env` secrets away from coding agents

A `.gitignore` entry keeps a file out of commits. Do not rely on it to keep an agent from reading the file.

The tool behaviour below was read from the vendors' docs on 2027-01-02. Apart from the one test below, it has not been tested here, and it can change between versions.

Tested 2027-01-02 with a fake file: Claude Code read a `project.env` under the home folder, and refused it once
`Read(~/**/*.env)` was added. Shell commands were not tested.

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

   [`deny-env-reads.zsh`](../../scripts/deny-env-reads.zsh) adds these for you, keeping your other settings
   and saving a backup:

   ```zsh
   zsh scripts/deny-env-reads.zsh
   ```

   This is not a complete barrier for shell commands. Claude Code's sandbox is the control for those.

4. Where the secret matters, run the agent in a container that never mounts the env file.

## What this repo's OpenCode container does

[`root_mounts.py`](../../experiments/nemotron-opencode/root_mounts.py) covers secret-named files and folders inside the mounted project when the container starts. Limits:

- It goes by name only. A secret pasted into an ordinary file stays readable.
- A secret file created after the container starts is not covered.
- It protects only what runs in that container, not an OpenCode or Claude Code started on the host.

The experiment's launch scripts read their own settings from `~/.config/nemotron-opencode.env`, or else
`~/.config/losus-ai/nemotron-opencode/.env`, when one exists
([`env.zsh`](../../experiments/nemotron-opencode/env.zsh)).

## Related docs

- [Running OpenCode only in its guarded container](guarded-opencode.md)
