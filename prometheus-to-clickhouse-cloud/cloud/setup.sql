-- Run once on the ClickHouse Cloud service (PromQL private preview).
-- The Prometheus API endpoints and enable_time_series_table are already configured there.
CREATE DATABASE IF NOT EXISTS prometheus;
CREATE TABLE IF NOT EXISTS prometheus.metrics ENGINE = TimeSeries;
