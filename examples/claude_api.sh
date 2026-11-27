#!/usr/bin/env bash
# Claude via the Anthropic API (needs ANTHROPIC_API_KEY or an `ant auth login` profile)
gtb run --model anthropic/claude-opus-5-5 --effort high --n-concurrent 8 "$@"
