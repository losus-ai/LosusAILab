# Sourced by the launch scripts. Compose reads settings from this file, outside the repo, when it exists;
# otherwise from .env in this folder. Only the path is exported, not the values.
env_file=${XDG_CONFIG_HOME:-$HOME/.config}/losus-ai/nemotron-opencode/.env
[[ ! -f $env_file ]] || export COMPOSE_ENV_FILES=$env_file
unset env_file
