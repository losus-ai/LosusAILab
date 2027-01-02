#!/usr/bin/env zsh
# Run on the Spark.  zsh run.zsh        start the model if needed, then open OpenCode
#                    zsh run.zsh start  start the model only
#                    zsh run.zsh download  fetch the weights, once (needs internet)
#                    zsh run.zsh share  start it and offer it on your Tailscale address
#                    zsh run.zsh stop   stop it and free the GPU
# Starting also puts the model on localhost:8000, or on TAILNET_IP if the env file sets it (see env.zsh).
set -e
cd ${0:A:h}
source ./env.zsh
dc() { docker --context default compose "$@" }

if [[ $1 == stop ]]; then dc --profile tailnet down; exit; fi

if [[ $1 == download ]]; then dc --profile download run --rm download; exit; fi

dc up -d vllm
echo -n "Waiting for the model (a few minutes)"
for i in {1..90}; do
  dc logs vllm 2>&1 | grep -q 'Application startup complete' && break
  (( i == 90 )) && { echo "\nNot ready after 15 minutes. See: docker compose logs vllm"; exit 1 }
  echo -n .; sleep 10
done
echo " ready"

if [[ $1 == share ]]; then
  export TAILNET_IP=$(tailscale ip -4)
  dc --profile tailnet up -d gateway
  echo "Model at http://$TAILNET_IP:8000/v1, for every device your tailnet rules allow"
  exit
fi

# A running relay is left as it is, so this does not undo `share`.
if [[ -z $(dc --profile tailnet ps -q --status running gateway) ]]; then
  dc --profile tailnet up -d --no-deps gateway || {
    dc --profile tailnet rm -sf gateway
    echo "Warning: the model is not on port 8000 (is it taken?). OpenCode does not need it."
  }
fi
[[ $1 == start ]] || dc run --rm opencode
