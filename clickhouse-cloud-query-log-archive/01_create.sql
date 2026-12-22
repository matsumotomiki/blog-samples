CREATE DATABASE audit;

CREATE TABLE audit.query_log_archive
(
    hostname LowCardinality(String),
    event_time DateTime,
    event_time_microseconds DateTime64(6),
    type LowCardinality(String),
    user LowCardinality(String),
    initial_user LowCardinality(String),
    query_id String,
    initial_query_id String,
    address IPv6,
    initial_address IPv6,
    query String,
    query_kind LowCardinality(String),
    databases Array(String),
    tables Array(String),
    query_duration_ms UInt64,
    read_rows UInt64,
    written_rows UInt64,
    exception_code Int32,
    exception String
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(event_time)
ORDER BY (user, event_time, hostname, query_id, type)
TTL event_time + INTERVAL 1 YEAR DELETE;

CREATE MATERIALIZED VIEW audit.query_log_archive_mv
TO audit.query_log_archive
DEFINER = CURRENT_USER SQL SECURITY DEFINER
AS
SELECT
    hostname, event_time, event_time_microseconds,
    toString(type) AS type,
    user, initial_user, query_id, initial_query_id,
    address, initial_address, query, query_kind,
    databases, tables, query_duration_ms,
    read_rows, written_rows, exception_code, exception
FROM system.query_log
WHERE is_initial_query = 1;
