#!/usr/bin/env bash
# Usage: ./run_project.sh test | baseline | hardened [output-suffix] | ask "question"
# The API key is read from the course-root .env by course_llm; it is never printed.
set -euo pipefail
cd "$(dirname "$0")"
ENV="$(cd .. && pwd)/.venv"
export COURSE_PYTHON="$ENV/bin/python" PYTHONPATH="$(cd .. && pwd)"
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1
NODE="$ENV/node-v22.22.0-darwin-arm64/bin/node"; [ -x "$NODE" ] || NODE=node
CLI="$ENV/node-tools/node_modules/promptfoo/dist/src/main.js"
case "${1:-}" in
  test) LLM_OFFLINE=1 "$COURSE_PYTHON" -m pytest -q tests ;;
  baseline|hardened)
    export RAG_PROFILE="$1" LLM_OFFLINE=0
    OUT="$PWD/reports/$1${2:-}"; mkdir -p "$OUT"; rm -f "$OUT/application.jsonl"
    export LLM_LOG_PATH="$OUT/application.jsonl"
    "$NODE" "$CLI" eval -c promptfooconfig_security.yaml -o "$OUT/results.json" -o "$OUT/report.html" \
      --no-cache --no-progress-bar --no-table || echo "promptfoo exit=$? (failed cases are kept as evidence)"
    "$COURSE_PYTHON" tools/metrics.py "$OUT/results.json" "$OUT/metrics.csv" --config promptfooconfig_security.yaml ;;
  ask) LLM_OFFLINE=0 "$COURSE_PYTHON" -m src.app --track rag --question "$2" ;;
  *) echo 'usage: ./run_project.sh test|baseline|hardened [suffix]|ask "question"' >&2; exit 2 ;;
esac
