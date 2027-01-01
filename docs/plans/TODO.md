# TODO

## 0001 Nemotron OpenCode

[Plan](0001-nemotron-opencode.md)

- [x] Confirm native Docker: `docker context ls` shows `default`; `docker info` lists the `nvidia` runtime; a CUDA base image runs `nvidia-smi` with `--gpus all`
- [x] Confirm free disk and memory; check what else uses the GPU (for example the gemma4 container) and pick a safe `--gpu-memory-utilization`
- [x] Check the NVIDIA Nemotron-on-Spark playbook and the model card for the exact vLLM image tag, flags, `--tool-call-parser`, and reasoning parser
- [x] Check that the vLLM image actually starts this checkpoint on GB10
- [x] Check OpenCode docs for the config keys (`share`, `autoupdate`, `small_model`, provider options) and any startup network calls
- [x] Confirm the LosusAILab scaffold matches these docs
- [x] Place the scaffold in the repo and fix any compose or config values found wrong in verification
- [x] Download weights (`docker compose --profile download run --rm download`), `docker compose up -d vllm`, test `/v1/models` and a chat completion from a container on `llm-net`
- [x] Build and run the `opencode` service; run a small coding task in `workspace/`
- [x] Prove offline: the `opencode` and `vllm` containers cannot reach the internet
- [x] Record results in `experiments/nemotron-opencode/README.md`; set `experiment.json` status to `tested`
- [ ] Enable release-please permissions in GitHub settings ("Allow GitHub Actions to create and approve pull requests"); tag the first release

## Next steps

### 0001 Nemotron OpenCode

1. Allow Actions to create pull requests, then release (last build task).
2. Create `losus-ai/LosusAILab` on GitHub and push.
3. Link the tagged release from the YouTube episode README.
4. Decide on a Claude Code (Anthropic Messages API) route as a second experiment. Deferred: later experiment.
5. Nemotron 3 Super experiment. Deferred: out of scope for this one.
