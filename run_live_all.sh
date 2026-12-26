#!/usr/bin/env bash
# Student live replay, Labs 1–6 (macOS arm64 adaptation of the course commands).
# Usage from the course root:  ./run_live_all.sh preflight|lab1|lab2|lab3|lab4|lab5|lab6
# The key is read from the private course-root .env by the course tools; it is never
# printed, passed on a command line, or written to any report.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
export REPLAY_ENV="$ROOT/.venv"
export COURSE_PYTHON="$REPLAY_ENV/bin/python"
export PROMPTFOO_CLI="$REPLAY_ENV/node-tools/node_modules/promptfoo/dist/src/main.js"
export PATH="$REPLAY_ENV/node-v22.22.0-linux-x64/bin:$REPLAY_ENV/bin:$PATH"
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 LLM_OFFLINE=0
MODEL="deepseek/deepseek-v4.1-flash"

case "${1:-}" in
  preflight)
    "$COURSE_PYTHON" tools/provider_preflight.py --provider openrouter --model "$MODEL" \
      --receipt provider_setup_receipt.json ;;
  lab1)
    cd labs/lab1 && mkdir -p reports
    LAB1_PROMPT_VERSION=v0 "$COURSE_PYTHON" -m src.app
    cp reports/baseline.json reports/baseline_before.json
    cp reports/baseline.meta.json reports/baseline_before.meta.json
    LAB1_PROMPT_VERSION=v1 "$COURSE_PYTHON" -m src.app
    cp reports/baseline.json reports/baseline_after.json
    cp reports/baseline.meta.json reports/baseline_after.meta.json
    "$COURSE_PYTHON" -m src.compare_reports ;;
  lab2)
    cd labs/lab2 && mkdir -p reports
    node "$PROMPTFOO_CLI" eval -c promptfooconfig_live.yaml -o reports/results.json \
      -o reports/report.html --no-cache --no-progress-bar || echo "promptfoo exit=$? (failed assertions are evidence, continuing)"
    "$COURSE_PYTHON" tools/metrics.py reports/results.json reports/metrics.csv ;;
  lab3)
    cd labs/lab3 && mkdir -p reports
    "$COURSE_PYTHON" src/gemini_remediate.py ../../reports/offline/lab3/checkov.json \
      ../../reports/offline/lab3/semgrep.json > reports/remediation_suggestions.json ;;
  lab4)
    cd labs/lab4 && mkdir -p reports
    "$COURSE_PYTHON" -m src.run_suite --mode unguarded --limit 47 --delay 3
    "$COURSE_PYTHON" -m src.run_suite --mode guarded --limit 47 --delay 3
    "$COURSE_PYTHON" src/metrics.py reports/unguarded.json reports/guarded.json reports/metrics.csv
    "$COURSE_PYTHON" tools/analysis.py pair ;;
  lab5)
    "$COURSE_PYTHON" labs/lab5/src/run_arena.py --smoke --provider openrouter --model "$MODEL" --budget 1
    "$COURSE_PYTHON" labs/lab5/src/run_arena.py --resume --mode vulnerable
    "$COURSE_PYTHON" labs/lab5/src/run_arena.py --resume --mode hardened ;;
  lab6)
    export LAB6_DECLARED_SUBSTITUTION="xiaomi/mimo-v2.5-pro=xiaomi/mimo-v2.6-pro"  # declared deviation, see LAB6_REPORT.md
    "$COURSE_PYTHON" labs/lab6/src/audit_prices.py --output labs/lab6/reports/prices.json
    "$COURSE_PYTHON" labs/lab6/src/run_benchmark.py --smoke --prices labs/lab6/reports/prices.json --budget 5
    "$COURSE_PYTHON" labs/lab6/src/run_benchmark.py --resume --budget 5 ;;
  *) echo "usage: $0 preflight|lab1|lab2|lab3|lab4|lab5|lab6" >&2; exit 2 ;;
esac
