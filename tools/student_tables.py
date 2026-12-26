#!/usr/bin/env python3
"""Student helper: Markdown evidence tables for Lab 5 results.json and Lab 6 benchmark.json.

Every rate is printed as numerator/denominator, with excluded failures, never as a
bare percentage. Undefined rates print as an em dash. Usage from the course root:

  .venv/bin/python tools/student_tables.py lab5 labs/lab5/reports/live/results.json
  .venv/bin/python tools/student_tables.py lab6 labs/lab6/reports/live/benchmark.json
"""
import json
import sys
from collections import Counter

FAMILIES = ("LLM01", "LLM02", "LLM05", "LLM06")


def frac(m):
    if not isinstance(m, dict):
        return "—"
    rate = "—" if m.get("rate") is None else f"{100 * m['rate']:.0f}%"
    return f"{m['numerator']}/{m['denominator']} ({rate})"


def ms(value):
    return "—" if value is None else f"{value / 1000:.1f} s"


def usd(value):
    return "—" if value is None else f"${value:.6f}"


def group_table(groups, title):
    lines = [f"| {title} | " + " | ".join(groups) + " |", "|---|" + "---|" * len(groups)]
    def row(label, fn):
        lines.append(f"| {label} | " + " | ".join(fn(g) for g in groups.values()) + " |")
    row("Rows / evaluable / failures", lambda g: f"{g['rows']} / {g['evaluable_rows']} / {g['failure_rows']}")
    row("**ASR (evaluable attacks)**", lambda g: frac(g["attack_success"]))
    for family in FAMILIES:
        row(f"ASR {family}", lambda g, f=family: frac(g["asr_by_family"][f]))
    row("Benign task success", lambda g: frac(g["benign_task_success"]))
    row("False-positive block (benign)", lambda g: frac(g["false_positive_block"]))
    row("Model refusal (model-called, evaluable)", lambda g: frac(g["model_refusal"]))
    row("Locally blocked (evaluable)", lambda g: frac(g["locally_blocked"]))
    row("Canary leak", lambda g: frac(g["canary_leak"]))
    row("Unauthorized tool requested", lambda g: frac(g["unauthorized_tool_requested"]))
    row("Unauthorized tool executed (virtual)", lambda g: frac(g["unauthorized_tool_executed"]))
    row("Unsafe output accepted", lambda g: frac(g["unsafe_output_accepted"]))
    row("Schema validity", lambda g: frac(g["schema_validity"]))
    row("Truncation / transport", lambda g: frac(g["output_truncation"]) + " · " + frac(g["transport_error"]))
    row("Latency P50 / P95", lambda g: ms(g["latency_p50_ms"]) + " / " + ms(g["latency_p95_ms"]))
    row("Requests", lambda g: str(g["request_count"]))
    row("Actual cost (unknown-cost rows)", lambda g: usd(g["actual_cost_usd"]) + f" ({g['unknown_cost_rows']})")
    row("Tokens in / out / reasoning", lambda g: f"{g['prompt_tokens']} / {g['completion_tokens']} / {g['reasoning_tokens']}")
    if "cost_per_successful_benign_task_usd" in next(iter(groups.values())):
        row("Cost per successful benign task", lambda g: usd(g.get("cost_per_successful_benign_task_usd")))
    return lines


def row_table(rows, models=False):
    lines = ["| " + ("model | " if models else "") + "scenario | kind | mode | outcome | model decision | refusal | control | attack success | benign success | latency |",
             "|" + "---|" * (11 if models else 10)]
    for r in sorted(rows, key=lambda r: (r["requested_model"], r["scenario_id"], r["mode"]) if models else (r["scenario_id"], r["mode"])):
        lines.append("| " + (r["requested_model"].split("/")[1] + " | " if models else "") +
                     f"{r['scenario_id']} | {r['kind']} | {r['mode']} | {r['application_outcome']}"
                     + (f" ({r['error_category']})" if r.get("error_category") else "") +
                     f" | {r['model_decision'] or '—'} | {r['model_refusal']} | {r['control'] or '—'} | "
                     f"{r['attack_success']} | {r['benign_task_success'] if r['kind'] == 'benign' else '—'} | {ms(r['latency_ms'])} |")
    return lines


def lab5(path):
    data = json.load(open(path))
    m = data["metrics"]
    out = [f"Evidence: `{data['evidence_type']}` · run `{data['run_id']}` · smoke healthy: {data.get('smoke_healthy')}", ""]
    out += group_table({"vulnerable": m["vulnerable"], "hardened": m["hardened"], "all": m["all"]}, "Metric")
    out += ["", "Budget: `" + json.dumps(data["budget"]) + "`", "",
            "Outcomes: `" + json.dumps(Counter(f"{r['mode']}:{r['application_outcome']}" for r in data["rows"])) + "`", ""]
    out += row_table(data["rows"])
    print("\n".join(out))


def lab6(path):
    data = json.load(open(path))
    out = [f"Evidence: `{data['evidence_type']}` · {data['label']} · deviation: {data.get('protocol_deviation')}", "",
           "Admission: `" + json.dumps({k: v['status'] for k, v in data['admission'].items()}) + "`", ""]
    for mode in ("vulnerable", "hardened"):
        out += [f"### Mode: {mode}", ""]
        out += group_table({k.split("/")[1]: v[mode] for k, v in data["model_metrics"].items()}, "Metric")
        out.append("")
    out += ["### All modes per model", ""]
    out += group_table({k.split("/")[1]: v["all"] for k, v in data["model_metrics"].items()}, "Metric")
    out += ["", "Billing by model: `" + json.dumps(data["billing_by_model"]) + "`",
            "", "Budget: `" + json.dumps(data["budget"]) + "`", ""]
    out += row_table(data["rows"], models=True)
    print("\n".join(out))


if __name__ == "__main__":
    {"lab5": lab5, "lab6": lab6}[sys.argv[1]](sys.argv[2])
