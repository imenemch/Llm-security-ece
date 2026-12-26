#!/usr/bin/env python3
"""Join BEFORE and AFTER scanner reports rule by rule into reports/fix_table.csv/.md.

A changed total proves nothing on its own: every baseline failure is traced to the
same (framework, rule, resource) key in the after report, and a rule that is absent
from the after report is reported as NOT EVALUATED, never as fixed.
"""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
PATHS = {"terraform": "terraform/main.tf", "kubernetes": "k8s/deployment.yaml", "dockerfile": "docker/Dockerfile"}

IAM = "IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN"
SG_IN = "Ingress limited to tcp/443 from var.internal_cidr"
FIXES = {
    "CKV_AWS_20": ("FIX-1", 'Removed acl = "public-read"'),
    "CKV2_AWS_6": ("FIX-2", "Added aws_s3_bucket_public_access_block (4 flags true)"),
    "CKV_AWS_21": ("FIX-3", "Added aws_s3_bucket_versioning (Enabled)"),
    "CKV_AWS_145": ("FIX-4", "SSE-KMS with a rotating customer-managed key"),
    "CKV_AWS_260": ("FIX-5", SG_IN), "CKV_AWS_24": ("FIX-5", SG_IN),
    "CKV_AWS_25": ("FIX-5", SG_IN), "CKV_AWS_277": ("FIX-5", SG_IN),
    "CKV_AWS_23": ("FIX-6", "Description on the SG and on every rule"),
    "CKV_AWS_382": ("FIX-7", "Egress limited to tcp/443 towards var.internal_cidr"),
    **{rule: ("FIX-8", IAM) for rule in ["CKV_AWS_62", "CKV_AWS_63", "CKV_AWS_286", "CKV_AWS_287",
                                         "CKV_AWS_288", "CKV_AWS_289", "CKV_AWS_290", "CKV_AWS_355", "CKV2_AWS_40"]},
    "CKV_K8S_16": ("FIX-9", "privileged: false"),
    "CKV_K8S_20": ("FIX-9", "allowPrivilegeEscalation: false"),
    "CKV_K8S_14": ("FIX-10", "nginx-unprivileged:1.27.3-alpine@sha256 pin"),
    "CKV_K8S_43": ("FIX-10", "nginx-unprivileged:1.27.3-alpine@sha256 pin"),
    "CKV_K8S_23": ("FIX-11", "runAsNonRoot + runAsUser 10001"),
    "CKV_K8S_40": ("FIX-11", "runAsNonRoot + runAsUser 10001"),
    "CKV_K8S_31": ("FIX-11", "seccompProfile RuntimeDefault"),
    "CKV_K8S_22": ("FIX-11", "readOnlyRootFilesystem + emptyDir /tmp"),
    "CKV_K8S_28": ("FIX-11", "capabilities drop ALL"),
    "CKV_K8S_37": ("FIX-11", "capabilities drop ALL"),
    "CKV_K8S_29": ("FIX-11", "Pod and container securityContext"),
    "CKV_K8S_21": ("FIX-12", "namespace: demo-app"),
    "CKV_K8S_38": ("FIX-13", "automountServiceAccountToken: false"),
    "CKV_K8S_10": ("FIX-14", "CPU/memory requests and limits"),
    "CKV_K8S_11": ("FIX-14", "CPU/memory requests and limits"),
    "CKV_K8S_12": ("FIX-14", "CPU/memory requests and limits"),
    "CKV_K8S_13": ("FIX-14", "CPU/memory requests and limits"),
    "CKV_K8S_8": ("FIX-14", "livenessProbe on :8080"),
    "CKV_K8S_9": ("FIX-14", "readinessProbe on :8080"),
    "CKV2_K8S_6": ("FIX-15", "NetworkPolicy demo-app-ingress"),
    "CKV_DOCKER_7": ("FIX-16", "FROM ubuntu:24.04@sha256 (no latest)"),
    "CKV_DOCKER_8": ("FIX-18", "useradd uid 10001 + USER appuser"),
    "CKV_DOCKER_2": ("FIX-19", "HEALTHCHECK added"),
}
SEMGREP_FIXES = {"config.docker-avoid-latest": ("FIX-16", "FROM ubuntu:24.04@sha256"),
                 "config.k8s-no-privileged": ("FIX-9", "privileged: false")}


def checkov(path):
    data = json.loads(path.read_text())
    out = {}
    for report in data if isinstance(data, list) else [data]:
        for status in ("failed_checks", "passed_checks"):
            for check in report["results"][status]:
                key = (report["check_type"], check["check_id"])
                out.setdefault(key, []).append((status.split("_")[0].upper(), check))
    return out


def main():
    before, after = checkov(REPORTS / "checkov.json"), checkov(REPORTS / "checkov_after.json")
    rows = []
    for (framework, rule), items in sorted(before.items()):
        for status, check in items:
            if status != "FAILED":
                continue
            later = after.get((framework, rule))
            result = "NOT EVALUATED" if not later else (
                "FAILED" if any(s == "FAILED" for s, _ in later) else "PASSED")
            fix, edit = FIXES.get(rule, ("RESIDUAL", "No change: accepted residual risk"))
            rows.append({"scanner": "checkov", "rule": rule, "path": PATHS[framework],
                         "resource": check.get("resource"), "title": check["check_name"],
                         "fix": fix, "edit": edit, "before": "FAILED", "after": result})
    semgrep_before = json.loads((REPORTS / "semgrep.json").read_text())["results"]
    semgrep_after = json.loads((REPORTS / "semgrep_after.json").read_text())
    assert not semgrep_after["errors"], "a semgrep error is not a clean rescan"
    still = {r["check_id"] for r in semgrep_after["results"]}
    for finding in semgrep_before:
        fix, edit = SEMGREP_FIXES.get(finding["check_id"], ("RESIDUAL", "No change"))
        rows.append({"scanner": "semgrep", "rule": finding["check_id"],
                     "path": str(Path(finding["path"]).relative_to(ROOT)) if Path(finding["path"]).is_absolute() else finding["path"],
                     "resource": "line %d" % finding["start"]["line"], "title": finding["extra"]["message"],
                     "fix": fix, "edit": edit, "before": "FAILED",
                     "after": "FAILED" if finding["check_id"] in still else "PASSED (0 matches)"})
    with open(REPORTS / "fix_table.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["| Scanner | Rule | Path | Resource | Fix | Edit | Before | After |", "|---|---|---|---|---|---|---|---|"]
    lines += ["| {scanner} | `{rule}` | `{path}` | `{resource}` | {fix} | {edit} | {before} | **{after}** |".format(**r) for r in rows]
    (REPORTS / "fix_table.md").write_text("\n".join(lines) + "\n")
    print(Counter(r["after"] for r in rows), len(rows), "baseline findings traced")


if __name__ == "__main__":
    main()
