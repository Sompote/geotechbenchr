#!/usr/bin/env bash
# Claude via Claude Code on this computer: your Claude login, no API key.
# If the plan limit stops the run, log in again or wait, then: gtb run --resume runs/<folder>
gtb run --model claude-code/opus --effort high --n-concurrent 3 "$@"
