#!/usr/bin/env bash
# Any open or fine-tuned model behind vLLM. Start the server first, e.g.:
#   vllm serve Qwen/Qwen3.5-9B --served-model-name qwen9b --max-model-len 16384
# (a merged fine-tuned checkpoint works the same way: vllm serve path/to/merged ...)
MODEL=${MODEL:-qwen9b}
gtb run --model openai/$MODEL --base-url http://localhost:8000/v1 --max-tokens 8192 \
  --extra-body '{"chat_template_kwargs": {"enable_thinking": false}}' --n-concurrent 32 "$@"
# self-consistency and tool use:
#   ... --agent vote --n-samples 8 --temperature 0.6
#   ... --agent python
