"""Demo shop API that exposes Prometheus metrics.

A real HTTP server plus a built-in load generator, so the stack produces
counters, gauges and classic histograms without any extra container.
"""
import base64
import json
import os
import random
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from prometheus_client import (CONTENT_TYPE_LATEST, REGISTRY, Counter, Gauge,
                               Histogram, generate_latest)

PORT = int(os.environ.get("PORT", "8000"))

REQUESTS = Counter("http_requests_total", "Total HTTP requests",
                   ["method", "path", "status"])
DURATION = Histogram("http_request_duration_seconds", "HTTP request latency",
                     ["method", "path"],
                     buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5))
IN_FLIGHT = Gauge("http_requests_in_flight", "Requests currently being served")
ORDERS = Counter("orders_total", "Orders placed", ["product"])
REVENUE = Counter("order_revenue_yen_total", "Revenue in yen", ["product"])
QUEUE = Gauge("job_queue_length", "Background job queue length", ["queue"])

# path -> (method, mean latency seconds, error rate)
ROUTES = {
    "/api/products": ("GET", 0.020, 0.002),
    "/api/cart": ("GET", 0.035, 0.005),
    "/api/checkout": ("POST", 0.180, 0.030),
    "/api/search": ("GET", 0.090, 0.010),
}
PRODUCTS = {"coffee": 480, "tea": 420, "sandwich": 650}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, status, body=b"ok", ctype="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/metrics":
            return self._send(200, generate_latest(), CONTENT_TYPE_LATEST)
        self._handle()

    def do_POST(self):
        self._handle()

    def _handle(self):
        route = ROUTES.get(self.path)
        if route is None:
            REQUESTS.labels(self.command, "other", "404").inc()
            return self._send(404, b"not found")
        method, mean, err = route
        start = time.perf_counter()
        with IN_FLIGHT.track_inprogress():
            time.sleep(random.expovariate(1 / mean))
            status = 500 if random.random() < err else 200
            if status == 200 and self.path == "/api/checkout":
                product = random.choice(list(PRODUCTS))
                ORDERS.labels(product).inc()
                REVENUE.labels(product).inc(PRODUCTS[product])
        DURATION.labels(method, self.path).observe(time.perf_counter() - start)
        REQUESTS.labels(method, self.path, str(status)).inc()
        self._send(status)


def load_generator():
    weights = [50, 25, 8, 17]
    paths = list(ROUTES)
    while True:
        # traffic follows a slow wave so graphs are not flat
        rps = 12 + 8 * (1 + __import__("math").sin(time.time() / 120))
        path = random.choices(paths, weights)[0]
        method = ROUTES[path][0]
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}",
                                     method=method, data=b"" if method == "POST" else None)

        def fire(r=req):
            try:
                urllib.request.urlopen(r, timeout=10).read()
            except Exception:
                pass

        threading.Thread(target=fire, daemon=True).start()
        time.sleep(random.expovariate(rps))


def queue_simulator():
    lengths = {"email": 5.0, "thumbnail": 20.0}
    while True:
        for q in lengths:
            lengths[q] = max(0.0, lengths[q] + random.uniform(-3, 3.2))
            QUEUE.labels(q).set(round(lengths[q]))
        time.sleep(1)


def clickhouse_pusher(url, user, password, job, interval):
    """Push every metric straight into the ClickHouse TimeSeries table with a SQL INSERT.

    No Prometheus, no agent: one HTTP request per interval with all current samples.
    """
    query = ("INSERT INTO prometheus.metrics "
             "(metric_name, tags, samples, metric_family, type, unit, help) FORMAT JSONEachRow")
    endpoint = f"{url}/?{urllib.parse.urlencode({'query': query})}"
    auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
    instance = f"{os.uname().nodename}:{PORT}"
    while True:
        time.sleep(interval - time.time() % interval)
        now = time.time()
        ts = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(now)) + f".{int(now % 1 * 1000):03d}"
        rows = []
        for family in REGISTRY.collect():
            for sample in family.samples:
                rows.append(json.dumps({
                    "metric_name": sample.name,
                    "tags": {**sample.labels, "job": job, "instance": instance},
                    "samples": [[ts, sample.value]],
                    "metric_family": family.name, "type": family.type,
                    "unit": family.unit, "help": family.documentation,
                }))
        req = urllib.request.Request(endpoint, "\n".join(rows).encode(), {"Authorization": auth})
        try:
            urllib.request.urlopen(req, timeout=10).read()
        except Exception as e:  # keep serving; the next interval retries with fresh values
            print(f"push to clickhouse failed: {e}", flush=True)


if __name__ == "__main__":
    if os.environ.get("CLICKHOUSE_URL"):
        threading.Thread(target=clickhouse_pusher, daemon=True, args=(
            os.environ["CLICKHOUSE_URL"], os.environ.get("CLICKHOUSE_USER", "default"),
            os.environ.get("CLICKHOUSE_PASSWORD", ""), os.environ.get("PUSH_JOB", "shop-direct"),
            int(os.environ.get("PUSH_INTERVAL", "5")))).start()
    threading.Thread(target=load_generator, daemon=True).start()
    threading.Thread(target=queue_simulator, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
