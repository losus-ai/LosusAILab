# Sourced by the launch scripts. Compose reads settings from the first of these files, outside the repo,
# that exists; otherwise from .env in this folder. Only the path is exported, not the values.
config=${XDG_CONFIG_HOME:-$HOME/.config}
for env_file in $config/nemotron-opencode.env $config/losus-ai/nemotron-opencode/.env; do
  if [[ -f $env_file ]]; then export COMPOSE_ENV_FILES=$env_file; break; fi
done
unset env_file config
