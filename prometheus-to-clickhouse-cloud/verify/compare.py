#!/usr/bin/env python3
"""Run the same PromQL against Prometheus and ClickHouse and compare the results.

Each query is evaluated twice: as an instant query at --time and as a range
query over [--time - --range, --time]. Results are compared series by series.

  python3 verify/compare.py                    # evaluate at now-60s, 10m range
  python3 verify/compare.py --time 1795657000 --range 1800 --md verify/results.md
"""
import argparse
import base64
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import os

PROM = os.environ.get("PROM_URL", "http://localhost:9090") + "/api/v1"
# ClickHouse defaults to the local container; for ClickHouse Cloud set
#   CH_URL=https://<host>:8443 CH_USER=default CH_PASSWORD=...
CH = os.environ.get("CH_URL", "http://localhost:8123") + "/prometheus/api/v1"
CH_AUTH = "Basic " + base64.b64encode(
    f"{os.environ.get('CH_USER', 'default')}:{os.environ.get('CH_PASSWORD', 'clickhouse')}".encode()).decode()
CH_PARAMS = {"database": "prometheus", "table": "metrics"}
REL_TOL = 1e-9


def call(base, endpoint, params, clickhouse):
    if clickhouse:
        params = {**params, **CH_PARAMS}
    req = urllib.request.Request(f"{base}/{endpoint}?{urllib.parse.urlencode(params)}")
    if clickhouse:
        req.add_header("Authorization", CH_AUTH)
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        body = e.read()
    elapsed = (time.perf_counter() - start) * 1000
    try:
        doc = json.loads(body)
    except ValueError:
        return None, body.decode(errors="replace").strip()[:300], elapsed
    if doc.get("status") != "success":
        return None, str(doc.get("error", doc))[:300], elapsed
    return doc["data"], None, elapsed


def normalize(data):
    """-> {labels: {timestamp: value}}"""
    kind, result = data["resultType"], data["result"]
    if kind in ("scalar", "string"):
        return {(): {float(result[0]): float(result[1]) if kind == "scalar" else result[1]}}
    out = {}
    for series in result:
        key = tuple(sorted(series["metric"].items()))
        points = series["values"] if kind == "matrix" else [series["value"]]
        out[key] = {float(ts): float(v) for ts, v in points}
    return out


def same(a, b):
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    if math.isnan(a) and math.isnan(b):
        return True
    return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=1e-12)


def diff(prom, ch):
    """-> (ok, detail)"""
    p, c = normalize(prom), normalize(ch)
    if prom["resultType"] != ch["resultType"]:
        return False, f"result type {prom['resultType']} vs {ch['resultType']}"
    if p.keys() != c.keys():
        only_p, only_c = len(p.keys() - c.keys()), len(c.keys() - p.keys())
        return False, f"series differ (prometheus only: {only_p}, clickhouse only: {only_c})"
    points = bad = 0
    worst = 0.0
    for key, pv in p.items():
        cv = c[key]
        if pv.keys() != cv.keys():
            return False, f"timestamps differ for {dict(key)} ({len(pv)} vs {len(cv)} points)"
        for ts, a in pv.items():
            points += 1
            b = cv[ts]
            if not same(a, b):
                bad += 1
                if not isinstance(a, str) and a:
                    worst = max(worst, abs(a - b) / abs(a))
    if bad:
        return False, f"{bad}/{points} values differ (max rel diff {worst:.2e})"
    return True, f"{len(p)} series / {points} points"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", default=str(Path(__file__).with_name("queries.txt")))
    ap.add_argument("--time", type=float, default=None, help="evaluation time (unix seconds)")
    ap.add_argument("--range", type=int, default=600, help="range query length in seconds")
    ap.add_argument("--step", type=int, default=15)
    ap.add_argument("--md", help="also write a markdown report to this path")
    args = ap.parse_args()

    at = args.time or math.floor(time.time() - 60)
    rows, section = [], ""
    counts = {"match": 0, "differ": 0, "error": 0}
    for line in Path(args.queries).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            section = line.lstrip("# ")
            continue
        for mode, endpoint, params in (
            ("instant", "query", {"query": line, "time": at}),
            ("range", "query_range", {"query": line, "start": at - args.range, "end": at, "step": args.step}),
        ):
            p, perr, pms = call(PROM, endpoint, params, False)
            c, cerr, cms = call(CH, endpoint, params, True)
            if perr or cerr:
                status = "error"
                detail = "; ".join(f"{n}: {e}" for n, e in (("prometheus", perr), ("clickhouse", cerr)) if e)
            else:
                ok, detail = diff(p, c)
                status = "match" if ok else "differ"
            counts[status] += 1
            rows.append((section, line, mode, status, detail, pms, cms))
            mark = {"match": "OK  ", "differ": "DIFF", "error": "ERR "}[status]
            print(f"{mark} {mode:7} {line}\n       {detail}  [prom {pms:.0f}ms / ch {cms:.0f}ms]")

    summary = (f"evaluated at {at:.0f} ({time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime(at))}), "
               f"range {args.range}s step {args.step}s — "
               f"{counts['match']} match, {counts['differ']} differ, {counts['error']} error")
    print("\n" + summary)

    if args.md:
        out = ["# PromQL comparison: Prometheus vs ClickHouse", "", summary, "",
               "| section | query | mode | result | detail | prom ms | ch ms |", "|---|---|---|---|---|---|---|"]
        for section, q, mode, status, detail, pms, cms in rows:
            esc = lambda s: s.replace("|", "\\|")
            out.append(f"| {section} | `{esc(q)}` | {mode} | {status} | {esc(detail)} | {pms:.0f} | {cms:.0f} |")
        Path(args.md).write_text("\n".join(out) + "\n")
    sys.exit(0 if counts["differ"] == 0 and counts["error"] == 0 else 1)


if __name__ == "__main__":
    main()
