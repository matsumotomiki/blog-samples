#!/usr/bin/env bash
# Render the Prometheus configs for ClickHouse Cloud from .env.cloud.
#   cloud/gen.sh            Prometheus scrapes only (before the migration)
#   cloud/gen.sh remote     Prometheus also remote-writes to ClickHouse Cloud
set -euo pipefail
cd "$(dirname "$0")"
set -a; . ./.env.cloud; set +a
mkdir -p generated/secrets
printf '%s' "$CH_CLOUD_PASSWORD" > generated/secrets/ch_password
chmod 644 generated/secrets/ch_password

remote_write() {
cat <<YAML

remote_write:
  - url: https://${CH_CLOUD_HOST}:8443/prometheus/api/v1/write?database=prometheus&table=metrics
    basic_auth:
      username: ${CH_CLOUD_USER}
      password_file: /etc/prometheus/secrets/ch_password
YAML
}

scrape() {
cat <<YAML
global:
  scrape_interval: 5s

scrape_configs:
  - job_name: shop
    static_configs:
      - targets: ["app:8000"]
YAML
}

{ scrape; [ "${1:-}" = remote ] && remote_write; true; } > generated/prometheus.yml
{ scrape; remote_write; } > generated/agent.yml
echo "generated/prometheus.yml: $([ "${1:-}" = remote ] && echo 'scrape + remote_write' || echo 'scrape only')"
