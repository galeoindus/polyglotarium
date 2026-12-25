# syntax=docker/dockerfile:1.7
FROM python:3.12-slim
ARG TARGETARCH
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    PATH="/opt/checkov-venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    STATE_DB=/data/mastercode_owl.sqlite3 \
    MAX_SOURCE_BYTES=21474836480 MAX_SHARD_BYTES=536870912 MAX_SHARD_FILES=10000 \
    MAX_TREE_ENTRIES=500000 MAX_TREE_OUTPUT_BYTES=134217728 MAX_FILE_BYTES=52428800 MAX_REPORT_BYTES=134217728 \
    MAX_QUEUED_SCANS=10 SCAN_CONCURRENCY=1 SCAN_TIMEOUT=3600 CLONE_TIMEOUT=1800 TMPDIR=/work

# Install the local scanner toolchain at fixed, reviewed versions. Binary
# downloads are checksum-verified where upstream publishes stable checksums.
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates curl shellcheck passwd \
    && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    arch="${TARGETARCH:-$(dpkg --print-architecture)}"; \
    case "$arch" in \
      amd64) gl_arch="linux_x64"; trivy_arch="Linux-64bit"; osv_arch="amd64"; action_arch="amd64"; \
             gl_sha="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"; \
             trivy_sha="c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6"; \
             action_sha="8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8" ;; \
      arm64) gl_arch="linux_arm64"; trivy_arch="Linux-ARM64"; osv_arch="arm64"; action_arch="arm64"; \
             gl_sha="e4a487ee7ccd7d3a7f7ec08657610aa3606637dab924210b3aee62570fb4b080"; \
             trivy_sha="fd74c0251b136a68532f1cdbe38c3a52c2da1b4f11b0b81f643babfbc36ca595"; \
             action_sha="325e971b6ba9bfa504672e29be93c24981eeb1c07576d730e9f7c8805afff0c6" ;; \
      *) echo "Unsupported TARGETARCH: $arch" >&2; exit 1 ;; \
    esac; \
    curl -fsSL "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_${gl_arch}.tar.gz" -o /tmp/gitleaks.tgz; \
    echo "${gl_sha}  /tmp/gitleaks.tgz" | sha256sum -c -; \
    tar -xzf /tmp/gitleaks.tgz -C /usr/local/bin gitleaks; \
    curl -fsSL "https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_${trivy_arch}.tar.gz" -o /tmp/trivy.tgz; \
    echo "${trivy_sha}  /tmp/trivy.tgz" | sha256sum -c -; \
    tar -xzf /tmp/trivy.tgz -C /usr/local/bin trivy; \
    curl -fsSL "https://github.com/google/osv-scanner/releases/download/v2.8.1/osv-scanner_linux_${osv_arch}" -o /usr/local/bin/osv-scanner; \
    chmod 0755 /usr/local/bin/osv-scanner; \
    curl -fsSL "https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_${action_arch}.tar.gz" -o /tmp/actionlint.tgz; \
    echo "${action_sha}  /tmp/actionlint.tgz" | sha256sum -c -; \
    tar -xzf /tmp/actionlint.tgz -C /usr/local/bin actionlint; \
    chmod 0755 /usr/local/bin/gitleaks /usr/local/bin/trivy /usr/local/bin/osv-scanner /usr/local/bin/actionlint; \
    rm -f /tmp/gitleaks.tgz /tmp/trivy.tgz /tmp/actionlint.tgz

WORKDIR /app
COPY runner/requirements.txt /app/requirements.txt
COPY runner/requirements-security.txt /app/requirements-security.txt
RUN pip install -r requirements.txt && pip install -r requirements-security.txt \
    && python -m venv /opt/checkov-venv \
    && /opt/checkov-venv/bin/pip install --no-cache-dir checkov==3.2.380
COPY runner/main.py /app/main.py
COPY rules/ /app/rules/
RUN useradd --create-home --uid 10001 runner && mkdir -p /tmp/runner-home /data /work \
    && chown -R runner:runner /app /tmp/runner-home /data /work
USER runner
VOLUME ["/data", "/work"]
EXPOSE 4000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "4000", "--workers", "1"]
