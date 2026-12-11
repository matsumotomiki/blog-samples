#!/usr/bin/env python3
"""Backfill ClickHouse Cloud with what Prometheus collected before remote_write was enabled.

ClickHouse Cloud cannot reach a Prometheus on a private network, so instead of letting
ClickHouse pull with url() (migrate/backfill.sh), this script reads raw samples from the
Prometheus HTTP API and pushes them with INSERT ... FORMAT JSONEachRow.

  CH_URL=https://<host>:8443 CH_USER=default CH_PASSWORD=... python3 migrate/backfill_push.py
"""
import base64
import json
import os
import time
import urllib.parse
import urllib.request

PROM = os.environ.get("PROM_URL", "http://localhost:9090")
CH = os.environ["CH_URL"]
AUTH = "Basic " + base64.b64encode(f"{os.environ.get('CH_USER', 'default')}:{os.environ['CH_PASSWORD']}".encode()).decode()
TABLE = os.environ.get("CH_TABLE", "prometheus.metrics")
WINDOW = int(os.environ.get("WINDOW", "900"))  # seconds per request to Prometheus


def clickhouse(query, body=None):
    url = f"{CH}/?{urllib.parse.urlencode({'query': query, 'async_insert': 0, 'date_time_input_format': 'best_effort'})}"
    req = urllib.request.Request(url, data=body if body is not None else b"", headers={"Authorization": AUTH})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read().decode().strip()


def prometheus(path, **params):
    with urllib.request.urlopen(f"{PROM}{path}?{urllib.parse.urlencode(params)}", timeout=300) as r:
        return json.load(r)["data"]


# The samples table has one row per sample in older TimeSeries versions and one row per
# time bucket (with min_time / max_time and an array of samples) in newer ones, as on ClickHouse Cloud.
bucketed = "min_time" in clickhouse(f"DESCRIBE timeSeriesSamples({TABLE})")
OLDEST, NEWEST, COUNT = (("min(min_time)", "max(max_time)", "sum(length(samples))") if bucketed
                         else ("min(timestamp)", "max(timestamp)", "count()"))

# First sample that arrived through remote_write: everything older is missing in ClickHouse.
cutoff_ms = int(clickhouse(f"SELECT toUnixTimestamp64Milli({OLDEST}) FROM timeSeriesSamples({TABLE})"))
start_ms = prometheus("/api/v1/status/tsdb")["headStats"]["minTime"]
fmt = lambda ms: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ms / 1000))
print(f"backfilling {fmt(start_ms)} .. {fmt(cutoff_ms)}")

end = (cutoff_ms + 999) // 1000
total = 0
while end * 1000 > start_ms:
    series = prometheus("/api/v1/query", query='{__name__=~".+"}[%ds]' % WINDOW, time=end)["result"]
    rows = []
    for s in series:
        samples = [[int(round(float(ts) * 1000)), float(v)] for ts, v in s["values"] if round(float(ts) * 1000) < cutoff_ms]
        if not samples:
            continue
        tags = {k: v for k, v in s["metric"].items() if k != "__name__"}
        rows.append(json.dumps({"metric_name": s["metric"]["__name__"], "tags": tags,
                                "samples": [[ms / 1000, v] for ms, v in samples]}))
        total += len(samples)
    if rows:
        clickhouse(f"INSERT INTO {TABLE} (metric_name, tags, samples) FORMAT JSONEachRow", "\n".join(rows).encode())
    print(f"  window ending {fmt(end * 1000)}: {len(rows)} series")
    end -= WINDOW

print(f"inserted {total} samples")
print(clickhouse(f"SELECT {COUNT} AS samples, {OLDEST} AS oldest, {NEWEST} AS newest FROM timeSeriesSamples({TABLE}) FORMAT TSVWithNames"))
