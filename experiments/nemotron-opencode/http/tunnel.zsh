#!/usr/bin/env zsh
# Forward localhost:8000 to the vllm container, which publishes no ports.
# Run on the machine that runs the HTTP client. Needs `docker compose up -d vllm` on the Spark.
set -e
spark=${SPARK:-spark-db62}
ip=$(ssh $spark 'docker --context default inspect -f "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}" $(docker --context default ps -q -f label=com.docker.compose.project=nemotron-local -f label=com.docker.compose.service=vllm)')
echo "Forwarding localhost:8000 to $ip:8000 (Ctrl-C to stop)"
exec ssh -N -L 8000:$ip:8000 $spark
