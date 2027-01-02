#!/usr/bin/env zsh
# Forward localhost:8000 to the vllm container, which publishes no ports.
# Run on the machine that runs the HTTP client: the Spark (also under JetBrains remote
# development), or another machine, which goes over SSH. Needs `docker compose up -d vllm` on the Spark.
set -e
spark=${SPARK:-spark-db62}
if curl -sf -m 3 -o /dev/null http://localhost:8000/v1/models; then
  echo "localhost:8000 already reaches the model; no forward needed."
  exit
fi
find='id=$(docker --context default ps -q -f label=com.docker.compose.project=nemotron-local -f label=com.docker.compose.service=vllm)
[ -n "$id" ] && docker --context default inspect -f "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}" $id'

if ip=$(sh -c $find 2>/dev/null) && [[ -n $ip ]]; then
  echo "Forwarding localhost:8000 to $ip:8000 (Ctrl-C to stop)"
  exec python3 -I ${0:A:h}/relay.py $ip
fi
ip=$(ssh $spark $find) || { print -u2 "vllm is not running on $spark"; exit 1 }
echo "Forwarding localhost:8000 to $ip:8000 over SSH (Ctrl-C to stop)"
exec ssh -N -L 8000:$ip:8000 $spark
