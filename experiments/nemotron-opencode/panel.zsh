#!/usr/bin/env zsh
# Stands in for the `opencode` program in the JetBrains OpenCode Web Panel, so the panel's server
# runs in the same offline container as root.zsh, with secret files hidden.
# Set the plugin's OpenCode path to this file and turn its shared service off.
set -e
here=${0:A:h}
root=${PWD:A}
out=${XDG_RUNTIME_DIR:-$HOME/.cache}/nemotron-panel
mkdir -p -m 700 $out

# what the plugin asks for, to see how it drives OpenCode (variable names only, never values)
print -r -- "$(date +%T) cwd=$root args=$* env=${(j:,:)${(ok)parameters[(I)OPENCODE*]}}" >> $out/calls.log

if [[ $1 != serve ]]; then
  # --version and other probes: same image, no network, nothing mounted
  exec docker --context default run --rm -i --network none nemotron-local-opencode "$@"
fi

[[ $root != / && $root != $HOME:A ]] || { print -u2 "refusing to serve $root"; exit 1 }
[[ -n $OPENCODE_SERVER_PASSWORD$OPENCODE_PASSWORD ]] || { print -u2 "refusing to serve without a password"; exit 1 }
[[ " $* " != *" --service "* ]] || { print -u2 "turn the plugin's shared service off"; exit 1 }

port=0
args=("$@")
for (( i = 1; i <= $#args; i++ )); do
  [[ $args[i] == --port ]] && port=$args[i+1]
done

cd $here
source ./env.zsh
export WORKSPACE=$root MOUNT_AT=$root
{
  python3 -I root_mounts.py $root $out $root
  zsh run.zsh start
  docker --context default compose -f docker-compose.yml -f $out/override.json build -q opencode
} >&2
exec python3 -I panel_serve.py $port $root $out/override.json
