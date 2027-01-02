#!/usr/bin/env zsh
# OpenCode on your whole project root, in the offline container, with secret files hidden.
#   zsh root.zsh                 open it on ~/LosusAI/Projects
#   zsh root.zsh check           prove the hidden files read as empty and there is no internet
#   zsh root.zsh run "..."       one-off prompt (anything needing permission is refused)
#   ROOT=/some/folder zsh root.zsh
# Files created or renamed after it starts are not hidden. Restart it to hide them.
set -e
cd ${0:A:h}
source ./env.zsh
export WORKSPACE=${${ROOT:-$HOME/LosusAI/Projects}:A}
out=${XDG_RUNTIME_DIR:-$HOME/.cache}/nemotron-root
mkdir -p -m 700 $out

python3 -I root_mounts.py $WORKSPACE $out
session=$(<$out/last-run)/session.json
zsh run.zsh start
dc() { docker --context default compose -f docker-compose.yml -f $out/override.json "$@" }
dc build -q opencode

if [[ $1 == check ]]; then
  dc run --rm -T --no-deps --entrypoint sh opencode -c '
    n=0 bad=0
    while IFS= read -r p; do
      n=$((n+1))
      if [ -d "$p" ]; then [ -z "$(ls -A "$p")" ] || bad=$((bad+1))
      else [ -z "$(head -c1 "$p" 2>/dev/null)" ] || bad=$((bad+1)); fi
    done < /home/node/masked.txt
    echo "$n hidden paths checked, $bad readable"
    node -e "fetch(\"https://1.1.1.1\",{signal:AbortSignal.timeout(8000)}).then(()=>{console.log(\"internet: REACHABLE\");process.exit(1)}).catch(()=>console.log(\"internet: blocked\"))"
    [ $bad -eq 0 ]'
else
  rc=0
  dc run --rm opencode "$@" || rc=$?
  python3 -I exit_check.py $session || rc=1
  exit $rc
fi
