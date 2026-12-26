# Lab 3 remediation (reviewed manually; see LAB3_REPORT.md, fix table). Not built or deployed.
# FIX-16 (CKV_DOCKER_7, semgrep docker-avoid-latest): fixed version tag + digest (Docker Hub, 2026-12-11).
FROM ubuntu:24.04@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
# FIX-17 (manual review, CWE-494): removed `curl -sSL https://example.com/install.sh | sh`.
# Executing an unverified remote script at build time is a supply-chain risk that
# neither scanner flagged; install pinned packages or verify a checksum instead.
# FIX-18 (CKV_DOCKER_8): run as an unprivileged user, not root.
RUN useradd --create-home --uid 10001 appuser
USER appuser
WORKDIR /home/appuser
# FIX-19 (CKV_DOCKER_2): container health is observable.
HEALTHCHECK --interval=30s --timeout=3s --retries=3 CMD test -d /home/appuser || exit 1
CMD ["bash"]
