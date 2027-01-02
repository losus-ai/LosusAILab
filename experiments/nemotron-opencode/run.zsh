#!/usr/bin/env zsh
# Run on the Spark.  zsh run.zsh        start the model if needed, then open OpenCode
#                    zsh run.zsh start  start the model only
#                    zsh run.zsh share  start it and offer it on your Tailscale address
#                    zsh run.zsh stop   stop it and free the GPU
set -e
cd ${0:A:h}
dc() { docker --context default compose "$@" }

if [[ $1 == stop ]]; then dc --profile tailnet down; exit; fi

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
elif [[ $1 != start ]]; then
  dc run --rm opencode
fi
