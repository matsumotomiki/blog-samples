# PromQL comparison: Prometheus vs ClickHouse

evaluated at 1796962489 (2026-12-11 04:14:49 UTC), range 900s step 15s — 83 match, 1 differ, 6 error

| section | query | mode | result | detail | prom ms | ch ms |
|---|---|---|---|---|---|---|
| selectors | `up` | instant | match | 1 series / 1 points | 30 | 77 |
| selectors | `up` | range | match | 1 series / 61 points | 12 | 84 |
| selectors | `http_requests_total{path="/api/checkout", status=~"5.."}` | instant | match | 1 series / 1 points | 4 | 113 |
| selectors | `http_requests_total{path="/api/checkout", status=~"5.."}` | range | match | 1 series / 61 points | 5 | 77 |
| selectors | `http_requests_in_flight offset 2m` | instant | match | 1 series / 1 points | 4 | 68 |
| selectors | `http_requests_in_flight offset 2m` | range | match | 1 series / 61 points | 6 | 77 |
| selectors | `count by (job) ({__name__=~"http_.+"})` | instant | match | 1 series / 1 points | 46 | 97 |
| selectors | `count by (job) ({__name__=~"http_.+"})` | range | match | 1 series / 61 points | 6 | 79 |
| rate / increase | `sum by (path) (rate(http_requests_total[1m]))` | instant | match | 4 series / 4 points | 5 | 82 |
| rate / increase | `sum by (path) (rate(http_requests_total[1m]))` | range | match | 4 series / 244 points | 5 | 85 |
| rate / increase | `sum by (path) (irate(http_requests_total[1m]))` | instant | match | 4 series / 4 points | 4 | 94 |
| rate / increase | `sum by (path) (irate(http_requests_total[1m]))` | range | match | 4 series / 244 points | 7 | 82 |
| rate / increase | `sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))` | instant | match | 1 series / 1 points | 32 | 103 |
| rate / increase | `sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))` | range | match | 1 series / 61 points | 5 | 106 |
| rate / increase | `topk(2, sum by (product) (increase(orders_total[5m])))` | instant | match | 2 series / 2 points | 39 | 87 |
| rate / increase | `topk(2, sum by (product) (increase(orders_total[5m])))` | range | differ | timestamps differ for {'product': 'coffee'} (55 vs 54 points) | 5 | 81 |
| rate / increase | `sum by (product) (increase(order_revenue_yen_total[5m])) / on(product) sum by (product) (increase(orders_total[5m]))` | instant | match | 3 series / 3 points | 16 | 106 |
| rate / increase | `sum by (product) (increase(order_revenue_yen_total[5m])) / on(product) sum by (product) (increase(orders_total[5m]))` | range | match | 3 series / 183 points | 7 | 132 |
| rate / increase | `resets(http_requests_total[5m])` | instant | match | 8 series / 8 points | 4 | 81 |
| rate / increase | `resets(http_requests_total[5m])` | range | match | 8 series / 488 points | 4 | 83 |
| histograms | `histogram_quantile(0.95, sum by (le, path) (rate(http_request_duration_seconds_bucket[5m])))` | instant | match | 4 series / 4 points | 9 | 92 |
| histograms | `histogram_quantile(0.95, sum by (le, path) (rate(http_request_duration_seconds_bucket[5m])))` | range | match | 4 series / 244 points | 24 | 97 |
| histograms | `histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))` | instant | match | 4 series / 4 points | 5 | 78 |
| histograms | `histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))` | range | match | 4 series / 244 points | 9 | 130 |
| histograms | `sum by (path) (rate(http_request_duration_seconds_sum[5m])) / sum by (path) (rate(http_request_duration_seconds_count[5m]))` | instant | match | 4 series / 4 points | 6 | 122 |
| histograms | `sum by (path) (rate(http_request_duration_seconds_sum[5m])) / sum by (path) (rate(http_request_duration_seconds_count[5m]))` | range | match | 4 series / 244 points | 4 | 115 |
| gauges / *_over_time | `avg_over_time(job_queue_length[5m])` | instant | match | 2 series / 2 points | 19 | 73 |
| gauges / *_over_time | `avg_over_time(job_queue_length[5m])` | range | match | 2 series / 122 points | 9 | 90 |
| gauges / *_over_time | `max_over_time(job_queue_length[5m]) - min_over_time(job_queue_length[5m])` | instant | match | 2 series / 2 points | 3 | 113 |
| gauges / *_over_time | `max_over_time(job_queue_length[5m]) - min_over_time(job_queue_length[5m])` | range | match | 2 series / 122 points | 4 | 141 |
| gauges / *_over_time | `quantile_over_time(0.9, job_queue_length[5m])` | instant | match | 2 series / 2 points | 4 | 77 |
| gauges / *_over_time | `quantile_over_time(0.9, job_queue_length[5m])` | range | match | 2 series / 122 points | 6 | 71 |
| gauges / *_over_time | `stddev_over_time(job_queue_length[5m])` | instant | match | 2 series / 2 points | 4 | 73 |
| gauges / *_over_time | `stddev_over_time(job_queue_length[5m])` | range | match | 2 series / 122 points | 5 | 76 |
| gauges / *_over_time | `deriv(job_queue_length[5m])` | instant | match | 2 series / 2 points | 5 | 70 |
| gauges / *_over_time | `deriv(job_queue_length[5m])` | range | match | 2 series / 122 points | 4 | 83 |
| gauges / *_over_time | `predict_linear(job_queue_length[5m], 600)` | instant | match | 2 series / 2 points | 5 | 78 |
| gauges / *_over_time | `predict_linear(job_queue_length[5m], 600)` | range | match | 2 series / 122 points | 5 | 83 |
| gauges / *_over_time | `changes(job_queue_length[1m])` | instant | match | 2 series / 2 points | 7 | 77 |
| gauges / *_over_time | `changes(job_queue_length[1m])` | range | match | 2 series / 122 points | 12 | 75 |
| gauges / *_over_time | `delta(job_queue_length[5m])` | instant | match | 2 series / 2 points | 3 | 84 |
| gauges / *_over_time | `delta(job_queue_length[5m])` | range | match | 2 series / 122 points | 5 | 77 |
| aggregations | `quantile(0.5, rate(http_requests_total[5m]))` | instant | match | 1 series / 1 points | 31 | 71 |
| aggregations | `quantile(0.5, rate(http_requests_total[5m]))` | range | match | 1 series / 61 points | 4 | 71 |
| aggregations | `stddev by (path) (rate(http_requests_total[5m]))` | instant | match | 4 series / 4 points | 6 | 79 |
| aggregations | `stddev by (path) (rate(http_requests_total[5m]))` | range | match | 4 series / 244 points | 4 | 93 |
| aggregations | `count_values("len", job_queue_length)` | instant | match | 2 series / 2 points | 4 | 80 |
| aggregations | `count_values("len", job_queue_length)` | range | match | 65 series / 122 points | 4 | 80 |
| aggregations | `bottomk(1, sum by (path) (rate(http_requests_total[5m])))` | instant | match | 1 series / 1 points | 5 | 79 |
| aggregations | `bottomk(1, sum by (path) (rate(http_requests_total[5m])))` | range | match | 1 series / 61 points | 8 | 87 |
| aggregations | `sum without (status, method) (rate(http_requests_total[5m]))` | instant | match | 4 series / 4 points | 15 | 80 |
| aggregations | `sum without (status, method) (rate(http_requests_total[5m]))` | range | match | 4 series / 244 points | 5 | 72 |
| binary operators / vector matching | `process_resident_memory_bytes / 1024 / 1024` | instant | match | 1 series / 1 points | 8 | 77 |
| binary operators / vector matching | `process_resident_memory_bytes / 1024 / 1024` | range | match | 1 series / 61 points | 6 | 78 |
| binary operators / vector matching | `sum(rate(http_requests_total[5m])) > bool 10` | instant | match | 1 series / 1 points | 4 | 82 |
| binary operators / vector matching | `sum(rate(http_requests_total[5m])) > bool 10` | range | match | 1 series / 61 points | 8 | 84 |
| binary operators / vector matching | `sum by (path) (rate(http_requests_total[5m])) > 2` | instant | match | 3 series / 3 points | 5 | 73 |
| binary operators / vector matching | `sum by (path) (rate(http_requests_total[5m])) > 2` | range | match | 4 series / 190 points | 18 | 110 |
| binary operators / vector matching | `sum by (instance, path) (rate(http_requests_total[5m])) * on(instance) group_left(version) python_info` | instant | match | 4 series / 4 points | 4 | 136 |
| binary operators / vector matching | `sum by (instance, path) (rate(http_requests_total[5m])) * on(instance) group_left(version) python_info` | range | match | 4 series / 244 points | 5 | 116 |
| binary operators / vector matching | `up{job="shop"} and on(instance) http_requests_in_flight` | instant | match | 1 series / 1 points | 4 | 99 |
| binary operators / vector matching | `up{job="shop"} and on(instance) http_requests_in_flight` | range | match | 1 series / 61 points | 4 | 113 |
| binary operators / vector matching | `up unless on(job) up{job="shop"}` | instant | match | 0 series / 0 points | 3 | 101 |
| binary operators / vector matching | `up unless on(job) up{job="shop"}` | range | match | 0 series / 0 points | 4 | 105 |
| subqueries / modifiers | `max_over_time(sum(rate(http_requests_total[1m]))[5m:30s])` | instant | match | 1 series / 1 points | 4 | 78 |
| subqueries / modifiers | `max_over_time(sum(rate(http_requests_total[1m]))[5m:30s])` | range | match | 1 series / 61 points | 4 | 75 |
| subqueries / modifiers | `rate(http_requests_total[1m] offset 1m)` | instant | match | 8 series / 8 points | 4 | 74 |
| subqueries / modifiers | `rate(http_requests_total[1m] offset 1m)` | range | match | 8 series / 488 points | 5 | 86 |
| functions | `label_replace(up, "host", "$1", "instance", "(.*):.*")` | instant | match | 1 series / 1 points | 4 | 71 |
| functions | `label_replace(up, "host", "$1", "instance", "(.*):.*")` | range | match | 1 series / 61 points | 4 | 74 |
| functions | `label_join(up, "target", "/", "job", "instance")` | instant | match | 1 series / 1 points | 3 | 70 |
| functions | `label_join(up, "target", "/", "job", "instance")` | range | match | 1 series / 61 points | 4 | 76 |
| functions | `time() - process_start_time_seconds` | instant | match | 1 series / 1 points | 3 | 76 |
| functions | `time() - process_start_time_seconds` | range | match | 1 series / 61 points | 5 | 92 |
| functions | `scalar(sum(http_requests_in_flight)) + vector(1)` | instant | match | 1 series / 1 points | 5 | 97 |
| functions | `scalar(sum(http_requests_in_flight)) + vector(1)` | range | match | 1 series / 61 points | 3 | 85 |
| functions | `absent(nonexistent_metric)` | instant | match | 1 series / 1 points | 18 | 83 |
| functions | `absent(nonexistent_metric)` | range | match | 1 series / 61 points | 3 | 83 |
| functions | `clamp_max(job_queue_length, 10)` | instant | match | 2 series / 2 points | 3 | 78 |
| functions | `clamp_max(job_queue_length, 10)` | range | match | 2 series / 122 points | 4 | 77 |
| functions | `round(sum by (path) (rate(http_requests_total[5m])), 0.1)` | instant | match | 4 series / 4 points | 4 | 74 |
| functions | `round(sum by (path) (rate(http_requests_total[5m])), 0.1)` | range | match | 4 series / 244 points | 4 | 73 |
| functions | `timestamp(up)` | instant | match | 1 series / 1 points | 4 | 77 |
| functions | `timestamp(up)` | range | match | 1 series / 61 points | 4 | 76 |
| not in the documented support list — expected to differ or fail | `sort_desc(sum by (path) (rate(http_requests_total[5m])))` | instant | error | clickhouse: Function sort_desc is not implemented | 7 | 48 |
| not in the documented support list — expected to differ or fail | `sort_desc(sum by (path) (rate(http_requests_total[5m])))` | range | error | clickhouse: Function sort_desc is not implemented | 4 | 47 |
| not in the documented support list — expected to differ or fail | `double_exponential_smoothing(job_queue_length[5m], 0.5, 0.5)` | instant | error | prometheus: invalid parameter "query": 1:1: parse error: function "double_exponential_smoothing" is not enabled; clickhouse: Function double_exponential_smoothing is not implemented | 13 | 52 |
| not in the documented support list — expected to differ or fail | `double_exponential_smoothing(job_queue_length[5m], 0.5, 0.5)` | range | error | prometheus: invalid parameter "query": 1:1: parse error: function "double_exponential_smoothing" is not enabled; clickhouse: Function double_exponential_smoothing is not implemented | 3 | 47 |
| not in the documented support list — expected to differ or fail | `histogram_fraction(0, 0.1, rate(http_request_duration_seconds_bucket[5m]))` | instant | error | clickhouse: Function histogram_fraction is not implemented | 8 | 44 |
| not in the documented support list — expected to differ or fail | `histogram_fraction(0, 0.1, rate(http_request_duration_seconds_bucket[5m]))` | range | error | clickhouse: Function histogram_fraction is not implemented | 6 | 51 |
