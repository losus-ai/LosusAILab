#!/usr/bin/env zsh
# curl the model from a shell on the Spark; no forward needed.
#   zsh curl.zsh                     list the models
#   zsh curl.zsh chat "a question"   one chat reply
#   zsh curl.zsh tool                expect a read_file tool call
set -e
id=$(docker --context default ps -q -f label=com.docker.compose.project=nemotron-local -f label=com.docker.compose.service=vllm)
[[ -n $id ]] || { print -u2 "vllm is not running; start it with run.zsh start"; exit 1 }
url=http://$(docker --context default inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $id):8000/v1

post() {
  curl -sS --fail-with-body "$url/chat/completions" \
    -H 'Content-Type: application/json' \
    -d "$1" | python3 -m json.tool
}
json() { python3 -I -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1" }

case ${1:-models} in
  models) curl -sS --fail-with-body "$url/models" | python3 -m json.tool ;;
  chat) post '{"model": "nemotron-3-nano", "max_tokens": 1000,
    "messages": [{"role": "user", "content": '"$(json "${2:-What color is the sky?}")"'}]}' ;;
  tool) post '{"model": "nemotron-3-nano", "max_tokens": 1000,
    "messages": [{"role": "user", "content": "What is in the file notes.txt? Use the tool."}],
    "tools": [{"type": "function", "function": {"name": "read_file", "description": "Read a file",
      "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}]}' ;;
  *) print -u2 "use: curl.zsh [models | chat \"a question\" | tool]"; exit 1 ;;
esac
