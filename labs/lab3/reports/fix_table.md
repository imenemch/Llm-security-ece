| Scanner | Rule | Path | Resource | Fix | Edit | Before | After |
|---|---|---|---|---|---|---|---|
| checkov | `CKV_DOCKER_2` | `docker/Dockerfile` | `/Dockerfile.` | FIX-19 | HEALTHCHECK added | FAILED | **PASSED** |
| checkov | `CKV_DOCKER_7` | `docker/Dockerfile` | `/Dockerfile.FROM` | FIX-16 | FROM ubuntu:24.04@sha256 (no latest) | FAILED | **PASSED** |
| checkov | `CKV_DOCKER_8` | `docker/Dockerfile` | `/Dockerfile.USER` | FIX-18 | useradd uid 10001 + USER appuser | FAILED | **PASSED** |
| checkov | `CKV2_K8S_6` | `k8s/deployment.yaml` | `Pod.default.demo-app.app-demo` | FIX-15 | NetworkPolicy demo-app-ingress | FAILED | **PASSED** |
| checkov | `CKV_K8S_10` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-14 | CPU/memory requests and limits | FAILED | **PASSED** |
| checkov | `CKV_K8S_11` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-14 | CPU/memory requests and limits | FAILED | **PASSED** |
| checkov | `CKV_K8S_12` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-14 | CPU/memory requests and limits | FAILED | **PASSED** |
| checkov | `CKV_K8S_13` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-14 | CPU/memory requests and limits | FAILED | **PASSED** |
| checkov | `CKV_K8S_14` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-10 | nginx-unprivileged:1.27.3-alpine@sha256 pin | FAILED | **PASSED** |
| checkov | `CKV_K8S_16` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-9 | privileged: false | FAILED | **PASSED** |
| checkov | `CKV_K8S_20` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-9 | allowPrivilegeEscalation: false | FAILED | **PASSED** |
| checkov | `CKV_K8S_21` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-12 | namespace: demo-app | FAILED | **PASSED** |
| checkov | `CKV_K8S_22` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | readOnlyRootFilesystem + emptyDir /tmp | FAILED | **PASSED** |
| checkov | `CKV_K8S_23` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | runAsNonRoot + runAsUser 10001 | FAILED | **PASSED** |
| checkov | `CKV_K8S_28` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | capabilities drop ALL | FAILED | **PASSED** |
| checkov | `CKV_K8S_29` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | Pod and container securityContext | FAILED | **PASSED** |
| checkov | `CKV_K8S_31` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | seccompProfile RuntimeDefault | FAILED | **PASSED** |
| checkov | `CKV_K8S_37` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | capabilities drop ALL | FAILED | **PASSED** |
| checkov | `CKV_K8S_38` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-13 | automountServiceAccountToken: false | FAILED | **PASSED** |
| checkov | `CKV_K8S_40` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-11 | runAsNonRoot + runAsUser 10001 | FAILED | **PASSED** |
| checkov | `CKV_K8S_43` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-10 | nginx-unprivileged:1.27.3-alpine@sha256 pin | FAILED | **PASSED** |
| checkov | `CKV_K8S_8` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-14 | livenessProbe on :8080 | FAILED | **PASSED** |
| checkov | `CKV_K8S_9` | `k8s/deployment.yaml` | `Deployment.default.demo-app` | FIX-14 | readinessProbe on :8080 | FAILED | **PASSED** |
| checkov | `CKV2_AWS_40` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV2_AWS_5` | `terraform/main.tf` | `aws_security_group.open_sg` | RESIDUAL | No change: accepted residual risk | FAILED | **FAILED** |
| checkov | `CKV2_AWS_6` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | FIX-2 | Added aws_s3_bucket_public_access_block (4 flags true) | FAILED | **PASSED** |
| checkov | `CKV2_AWS_61` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | RESIDUAL | No change: accepted residual risk | FAILED | **FAILED** |
| checkov | `CKV2_AWS_62` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | RESIDUAL | No change: accepted residual risk | FAILED | **FAILED** |
| checkov | `CKV_AWS_144` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | RESIDUAL | No change: accepted residual risk | FAILED | **FAILED** |
| checkov | `CKV_AWS_145` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | FIX-4 | SSE-KMS with a rotating customer-managed key | FAILED | **PASSED** |
| checkov | `CKV_AWS_18` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | RESIDUAL | No change: accepted residual risk | FAILED | **FAILED** |
| checkov | `CKV_AWS_20` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | FIX-1 | Removed acl = "public-read" | FAILED | **PASSED** |
| checkov | `CKV_AWS_21` | `terraform/main.tf` | `aws_s3_bucket.public_assets` | FIX-3 | Added aws_s3_bucket_versioning (Enabled) | FAILED | **PASSED** |
| checkov | `CKV_AWS_23` | `terraform/main.tf` | `aws_security_group.open_sg` | FIX-6 | Description on the SG and on every rule | FAILED | **PASSED** |
| checkov | `CKV_AWS_24` | `terraform/main.tf` | `aws_security_group.open_sg` | FIX-5 | Ingress limited to tcp/443 from var.internal_cidr | FAILED | **PASSED** |
| checkov | `CKV_AWS_25` | `terraform/main.tf` | `aws_security_group.open_sg` | FIX-5 | Ingress limited to tcp/443 from var.internal_cidr | FAILED | **PASSED** |
| checkov | `CKV_AWS_260` | `terraform/main.tf` | `aws_security_group.open_sg` | FIX-5 | Ingress limited to tcp/443 from var.internal_cidr | FAILED | **PASSED** |
| checkov | `CKV_AWS_277` | `terraform/main.tf` | `aws_security_group.open_sg` | FIX-5 | Ingress limited to tcp/443 from var.internal_cidr | FAILED | **PASSED** |
| checkov | `CKV_AWS_286` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_287` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_288` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_289` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_290` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_355` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_382` | `terraform/main.tf` | `aws_security_group.open_sg` | FIX-7 | Egress limited to tcp/443 towards var.internal_cidr | FAILED | **PASSED** |
| checkov | `CKV_AWS_62` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| checkov | `CKV_AWS_63` | `terraform/main.tf` | `aws_iam_policy.admin_policy` | FIX-8 | IAM policy reduced to s3:GetObject/ListBucket on one bucket ARN | FAILED | **PASSED** |
| semgrep | `config.docker-avoid-latest` | `docker/Dockerfile` | `line 2` | FIX-16 | FROM ubuntu:24.04@sha256 | FAILED | **PASSED (0 matches)** |
| semgrep | `config.k8s-no-privileged` | `k8s/deployment.yaml` | `line 20` | FIX-9 | privileged: false | FAILED | **PASSED (0 matches)** |
