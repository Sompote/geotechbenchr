#!/usr/bin/env bash
# Any model on OpenRouter (export OPENROUTER_API_KEY first)
gtb run --model openai/${MODEL:-deepseek/deepseek-chat} --base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY --n-concurrent 16 "$@"
