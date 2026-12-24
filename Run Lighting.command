#!/bin/zsh
set -eu
cd -- "$(dirname -- "$0")"
runtime="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
if [[ ! -x "$runtime" ]]; then runtime="$(command -v python3)"; fi
exec "$runtime" -B LightingBench/run.py "$@"
